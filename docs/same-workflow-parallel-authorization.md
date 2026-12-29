# 同一 workflow_id 内并行实施授权记录

日期：2026-12-29  
范围：只读记录人类对“同一 `workflow_id` 内并行”实施项的逐项授权。不改运行时，不改审查标准，不新增真实 LLM 调用，不改 CI，不实施同一 `workflow_id` 内并行，不替换默认串行路径 / `InMemoryBus`，不执行生产发布。

记录绑定提交：`1e1089b9af48530dab2e4fd993acc01f9ee1609f`  
开工基线：`mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`  
`1e1089b` 相对 `27fbc33` 只新增验收标准文档，运行时未变。

决定人：当前用户  
决定时间：2026-12-29  
决定方式：逐项明确选择。本次决定不由 `--auto-human` / `ScriptedHumanGateway` 代填。  
DeepSeek 参考填写稿只作为参考。本次记录以人类逐项确认结果为准。

## 人工授权

> 授权进入“同一 `workflow_id` 内并行实施授权记录”。本项只记录，不实施同一 `workflow_id` 内并行。若后续另开实施项，仅允许同一 `workflow_id` 内并行；默认仍串行；并行通过配置开关启用。不动默认串行状态机路径，不动 InMemoryBus，不动 Schema/审查标准。同一 `workflow_id` 内并行失败时明确报错并升级，不静默回退串行。回滚方式：关闭并行开关，回到同一 `workflow_id` 串行。生产级权限/监控、真实 Redis/S3 验证继续暂不实施。生产发布批准保留，但暂不执行。

该授权不等于已经实施同一 `workflow_id` 内并行，不等于已经执行生产发布，不等于质量合格，也不等于风险已消除。

## 逐项决定

| 事项 | 决定 |
|---|---|
| 是否授权进入本授权记录项 | 是，只做只读授权记录，本项不实施同一 `workflow_id` 内并行 |
| 下一项 | 同一 `workflow_id` 内并行 |
| 后续实施范围 | 仅允许同一 `workflow_id` 内并行；默认仍串行；并行通过配置开关启用 |
| 明确不做 | 不动默认串行状态机路径，不动 InMemoryBus，不动 Schema/审查标准 |
| 失败策略 | 同一 `workflow_id` 内并行失败时明确报错并升级，不静默回退串行 |
| 回滚方式 | 关闭并行开关，回到同一 `workflow_id` 串行 |
| 其他已解除项 | 生产级权限/监控、真实 Redis/S3 验证继续暂不实施 |
| 生产发布 | 批准保留，但暂不执行 |
| 责任人 | 当前用户 |
| 验收标准 | `docs/same-workflow-parallel-authorization-acceptance.md`，提交 `1e1089b` |

本项只授权，不实施。真正实施须另开实施项，并先提交该实施项验收标准。

## 当前实际状态

本授权记录落库后，实际状态仍未改变：

- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`，或受控 workflow 显式触发
- 默认 CI：仍不跑真实集成
- 远程 `main`：已删除
- 默认分支：`master`
- 同一 `workflow_id`：仍串行
- 不同 `workflow_id`：已有并行 runner
- 幂等/超时存储：默认 SQLite；Redis 仅显式开关启用
- 工件存储：默认本地 artifacts；S3 仅显式开关启用
- 总线：仍为 `InMemoryBus`
- 生产发布：批准保留，但暂不执行

## 范围与基线

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.44-redis-idempotency-timeout-store` / `815aef7`
- 本项开工基线：`mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`

## 回滚点

- 本项回滚：`mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`
- 功能回滚：`mvp-0.3.44-redis-idempotency-timeout-store` / `815aef7`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 旧 tag 不移动
- 本项不实施同一 `workflow_id` 内并行

## 已知限制继续保留

- 授权实施不等于已经实施
- 批准生产发布不等于已经执行生产发布
- 风险接受不等于风险消失
- 漏检不可判定
- 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass
- 受控真实集成进 CI 仍只是一次手动运行成功
- S3 工件存储 Fake/契约测试完成，未在真实 S3 验证
- Redis 幂等/超时存储 Fake/契约测试完成，未在真实 Redis 验证
- 不同 `workflow_id` 并行已经存在，不等于同一 `workflow_id` 内并行已经实施
- 只读统计报表仍按本地 artifacts 目录读取
- `ScriptedHumanGateway` 仅测试用，且未用于本次人工授权

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
125 passed, 7 skipped, 1 warning
```

7 个 skipped = 5 个真实 LLM 集成测试 + 1 个真实 S3 集成测试 + 1 个真实 Redis 集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`，也未设置 `MAS_RUN_S3_INTEGRATION=1` 或 `MAS_RUN_REDIS_INTEGRATION=1`。

## 不能写成

- 已经实施同一 workflow 内并行
- 已经替换默认串行状态机路径
- 已经替换 InMemoryBus
- 已经实施生产级权限平台或生产监控平台
- 已经执行生产发布
- 质量合格
- 风险已消除
- 真实 Redis 已验证
- 真实 S3 已验证
- 存储替换全部完成
- 默认 CI 已覆盖真实闭环
- 核心 pass 路径已稳定 pass

## 后续实施边界

本项通过后，是否开工“同一 `workflow_id` 内并行”实施项，需另行判定。该实施项必须先提交验收标准，再实施，再单独评审。不得把本授权记录直接当成已经实施并行。生产发布执行也必须单独开项。
