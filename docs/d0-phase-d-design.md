# 阶段 D0 设计评审

记录日期：2026-12-24

本文只做范围和设计，不实施多文档并行、Web、Redis、S3。阶段 D 实施要等稳定性样本和本设计评审通过。

## 1. 当前基线

- 单进程、同步调用、本地文件工件
- 编排器内存总线：`InMemoryBus`
- 工件：`artifacts/{workflow_id}/...`
- 幂等：`logs/idempotency.sqlite`，主键只有 `message_id`
- 审计：`logs/audit.jsonl` 追加写
- 人类门禁：CLI / `--auto-human`
- 超时：单进程 `TimeoutScheduler`，按 `workflow_id` 记录开始时间
- 默认 Mock；`--real-llm` 调用 `deepseek-chat`

## 2. 多 workflow 隔离与并行

### 2.1 隔离原则

每个 workflow 必须自带独立：

- `workflow_id`
- `correlation_id`
- 工件目录
- 状态机实例
- 人工门禁队列项

Agent 仍然不直连。并行只发生在编排器调度层。

### 2.2 幂等键与存储

当前问题：`seen_messages` 只用 `message_id`。并行后如果两个进程各自生成 ID，冲突概率低，但无法按 workflow 清理，也无法区分“同一 workflow 重放”和“另一 workflow 误用同一 ID”。

建议键：

| 存储 | 建议键 | 用途 |
|---|---|---|
| 幂等 | `workflow_id + message_id` | 同一 workflow 内去重；不同 workflow 互不影响 |
| 工作流状态 | `workflow_id` | 当前状态、revision_attempt、clarification_rounds |
| 人工任务 | `workflow_id + decision_id` | 澄清、验收、升级各自一条 |
| 超时登记 | `workflow_id + state` | 只超时当前运行态 |
| 审计 | `workflow_id + log_id` | 按 workflow 回放 |

SQLite 过渡方案：

```sql
CREATE TABLE seen_messages (
  workflow_id TEXT NOT NULL,
  message_id TEXT NOT NULL,
  seen_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (workflow_id, message_id)
);
```

Redis 替换时保持同一键语义，例如：

- `mas:idemp:{workflow_id}:{message_id}`
- `mas:wf:{workflow_id}:state`
- `mas:human:{workflow_id}:{decision_id}`

`correlation_id` 继续使用 `corr-{workflow_id}`，不单独做幂等主键。

### 2.3 并行边界

- 同一 `workflow_id` 内保持现有串行状态机
- 不同 `workflow_id` 可并行
- 同一文档重复提交必须生成新 `workflow_id`，不得复用旧工件目录
- 人工 `--auto-human` 仍仅用于测试，不得在并行生产路径默认打开

## 3. 人类队列 / CLI 升级为 Web / IM

当前 `HumanGateway` 三个方法保持不变：

- `clarify`
- `accept`
- `escalate`

D1 只替换实现，不改决策 Schema：

- CLI：继续作为本地/调试入口
- Web：待办列表、问题原文、回答表单、验收/驳回
- IM：只推送待办摘要和回写链接，不在聊天里直接改工件

接口设计：

```text
GET  /human/tasks?status=pending
GET  /human/tasks/{decision_id}
POST /human/tasks/{decision_id}/decision
```

`POST` 正文仍是现有 human decision Schema。答非所问的澄清继续拒绝。

## 4. 消息总线 / 对象存储替换点

| 当前 | 替换点 | 约束 |
|---|---|---|
| `InMemoryBus` | Redis Stream / 等价队列 | 信封字段不变；按 `workflow_id` 分区 |
| `artifacts/{workflow_id}` 本地目录 | S3 / 对象存储 | `artifact_ref` 仍用 `artifacts/{workflow_id}/...` 逻辑路径 |
| `logs/audit.jsonl` | 追加日志 + 对象存储归档 | 保持按 `workflow_id` 可回放 |
| `logs/idempotency.sqlite` | Redis / SQLite WAL | 键改为 `workflow_id + message_id` |

替换时编排器只依赖接口，不把供应商字段写进 Agent Schema。

## 5. 超时从单进程同步改为可调度

当前超时绑定一次同步 `call()`。并行后需要：

- 每个 `workflow_id + state` 一条超时登记
- worker 领取任务后刷新心跳
- 超时先重试 1 次，再升级人工
- 进程重启后能从持久化登记恢复未完成超时

不在 D0 实现分布式锁，只规定：同一 `workflow_id` 同一时刻只能有一个 runner。

## 6. 审计 / 推理层可观测性

保留现有：

- `llm_call` 的 `prompt_hash`、`validation_result`、`retry_count`、`latency_ms`
- `input_artifact_refs` 和 `input_content_hashes`

D1 增加：

- 按 `workflow_id` 查询完整时间线
- 统计 `verdict=fail`、升级、误拒、重试
- 将 `raw_output` 默认留在本地/私有存储，不进公开仓库

## 7. 回滚与权限

### 7.1 回滚粒度

- 工件只追加版本，不覆盖旧文件
- 回滚单位是 workflow，不是单条用例
- 可回滚到：上一版 `case_set`、上一版审查、澄清前
- 已 `COMPLETED` 的 workflow 不自动重开；需要新 workflow 或人工授权重跑

### 7.2 权限矩阵

| 角色 | 读文档/用例 | 写 Agent 输出 | 澄清/验收 | 回滚 | 看 raw trace |
|---|---|---|---|---|---|
| requirement_reviewer | 文档 | 仅自己的审查 JSON | 否 | 否 | 否 |
| test_case_writer | 文档、澄清、退回项 | 仅用例集 | 否 | 否 | 否 |
| test_case_reviewer | 文档、用例、澄清 | 仅审查 JSON | 否 | 否 | 否 |
| 人工评审 | 是 | 否 | 是 | 是 | 受限 |
| 编排器 | 是 | 写状态和工件索引 | 否 | 执行已授权回滚 | 是 |
| `--auto-human` | 测试专用 | 否 | 仅测试 | 否 | 否 |

Agent 不得互相调用，不得直接改人类决策。

## 8. 数据迁移 / 兼容

从本地文件迁到对象存储时：

- 旧 `artifacts/{workflow_id}` 原样上传，逻辑 ref 不变
- 旧 `audit.jsonl` 按行导入，保留原 `log_id`
- 旧幂等库迁移时补 `workflow_id`；历史行若无 workflow，放入 `legacy` 分区，只读不复用
- Schema 版本仍为 `1.0`；D1 不改三个 Agent 字段语义

## 9. 真实集成测试进 CI 的门槛

当前策略：继续手动门禁，不默认进 CI。

进入受控 CI 的最低条件：

1. CI 使用私有密钥，日志脱敏
2. 只跑配置检查或一条受控真实回归，不跑全量补样
3. 失败不自动重试到产生费用失控
4. `raw_output` 不作为公开构建产物
5. 默认分支仍保持 `MAS_RUN_INTEGRATION` 关闭

在这些条件满足前，真实集成测试继续手动执行并记录结果。

## 10. 阶段 D 进入门槛

以下全部满足前，不进入 D 实施：

1. P1 稳定性样本已记录
2. 运行时修复已提交并形成新基线
3. 本 D0 设计完成评审
4. 远程基线可共享
5. 不把单文档波动直接复制到多文档并行

## 11. 评审必须记录的覆盖缺口与约束

- 宽文档负向 `wf-034-wide` 是编写长度校验失败后提前升级，`generation_status=null`、`verdict=null`。它证明没有误 pass，但没有覆盖“正常宽文档审查 fail”路径。D0 评审需决定是否补一条正常负向样本。
- 真实集成测试继续手动门禁，不默认进 CI。
- `--auto-human` 仍是测试专用，不能当通用澄清。
- 公开仓库不得入库 `.env`、`artifacts/`、`logs/`、完整 `raw_output`。
- GitHub 默认分支目前仍是 `main`，代码在 `master`。D0 评审前应切换默认分支或同步 `main`。
- 当前运行时基线是 `mvp-0.3.4-real-hardening` / `a7bd9a8`。
