# 实施顺序与生产发布执行授权记录

日期：2026-12-28  
范围：只读记录人类对实施顺序、首个实施项范围、暂不实施项，以及是否执行生产发布的逐项授权。不改运行时，不改审查标准，不新增真实 LLM 调用，不改 CI，不实施任何被解除项，不执行生产发布。

记录绑定提交：`f2129287a3c05297a57e971f763702319a8410d6`  
开工基线：`mvp-0.3.29-second-prohibition-lift-production-release-decision-close` / `194430f`  
`f212928` 相对 `194430f` 只新增验收标准文档，运行时未变。

决定人：当前用户  
决定时间：2026-12-28  
决定方式：逐项明确选择。本次决定不由 `--auto-human` / `ScriptedHumanGateway` 代填。  
DeepSeek 参考填写稿只作为参考。本次记录以人类逐项确认结果为准。

## 人工授权

> 先实施受控真实集成进 CI。其他已解除项暂不实施。生产发布批准保留，但暂不执行。本项只记录授权，不实施，也不执行生产发布。

该授权不等于已经实施，不等于已经执行生产发布，不等于质量合格，也不等于风险已消除。

## 实施顺序总决定

| 事项 | 决定 |
|---|---|
| 先实施项 | 受控真实集成进 CI |
| 其他已解除项 | 暂不实施 |
| 生产发布 | 批准保留，但暂不执行 |

建议后续顺序仅作记录，不构成现在实施授权：

1. 受控真实集成进 CI
2. 删除 `main`
3. Redis/S3 存储替换
4. 同一 `workflow_id` 内并行
5. 生产级多租户权限平台
6. 生产监控平台
7. 生产发布执行，单独开项，最后做

## 首个实施项授权：受控真实集成进 CI

本项只授权，不实施。真正实施须另开实施项，并先提交验收标准。

范围：

- 仅允许手动触发或定时触发
- 不默认每次 PR 触发
- 只跑三条路径：核心 pass、宽文档负向、澄清闭环
- 失败只告警，不阻塞合并
- API Key 仅使用密钥管理，不入库
- `raw_output`、`llm_traces`、真实用户数据不入公开仓库
- 默认 `pytest` 仍跳过真实集成，只有显式触发才运行

明确不做：

- Redis/S3 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 生产级多租户权限平台
- 生产监控平台
- 生产发布执行

其他授权字段：

- 验收标准：另行先提交 `docs/controlled-real-llm-ci-acceptance.md`
- 回滚点：`mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`
- 责任人：当前用户
- 安全/密钥方案：密钥注入；日志与摘要脱敏；不打印 token、完整 `raw_output`、`llm_traces`
- 测试方案：默认套件不回归；显式触发时三条路径可执行；缺配置时清晰报错，不回退 Mock
- 是否允许改 CI：是，仅限上述受控触发范围；但本授权记录项本身不改 CI
- 是否允许改运行时：否。后续实施项只改 CI 配置、测试辅助脚本和文档，不改状态机、消息信封、Agent Schema、审查 prompt、审查标准

## 暂不实施项确认

| 事项 | 决定 |
|---|---|
| Redis/S3 存储替换 | 暂不实施 |
| 同一 `workflow_id` 内并行 | 暂不实施 |
| 删除 `main` | 暂不实施 |
| 生产级多租户权限平台 | 暂不实施 |
| 生产监控平台 | 暂不实施 |

## 生产发布执行授权

| 事项 | 决定 |
|---|---|
| 是否允许执行生产发布 | 暂不执行 |

说明：当前批准保留，但缺少精确发布 tag/commit、环境、窗口、备份、回滚、执行人。执行生产发布需另行提交生产发布执行授权记录，写清：

- 精确 tag/commit，不得用“最新 master”
- 发布环境
- 发布窗口
- 备份方案
- 回滚方案
- 发布后验证
- 执行人
- 失败回滚条件

## 当前实际状态

本授权记录落库后，实际状态仍未改变：

- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`
- 默认 CI：仍不跑真实集成
- `main`：仍保留，未删除
- 存储：仍为 SQLite / 本地 artifacts / `InMemoryBus`

## 范围与基线

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`

## 回滚点

- 本项回滚：`mvp-0.3.29-second-prohibition-lift-production-release-decision-close` / `194430f`
- 功能回滚：`mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 旧 tag 不移动
- 不 force push `main`
- 本项不删除 `main`

## 已知限制继续保留

- R1–R9 仍作为已知限制保留
- 授权实施不等于已经实施
- 批准生产发布不等于已经执行生产发布
- 风险接受不等于风险消失
- 漏检不可判定
- `ScriptedHumanGateway` 仅测试用，且未用于本次人工授权

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 不能写成

- 已经实施受控真实集成进 CI
- 已经实施 Redis/S3、同一 workflow 内并行、删除 main、生产级权限平台或生产监控平台
- 已经执行生产发布
- 质量合格
- 风险已消除
- 可以发布为生产质量结论
- 默认 CI 已覆盖真实闭环

## 后续实施边界

本项通过后，是否开工“受控真实集成进 CI”实施项，需另行判定。该实施项必须先提交验收标准，再实现，再单独评审。不得把本授权记录直接当成实施完成。生产发布执行也必须单独开项。
