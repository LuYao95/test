# Redis 幂等/超时存储实施授权记录

日期：2026-12-29  
范围：只读记录人类对“Redis 替换幂等/超时存储”实施项的逐项授权。不改运行时，不改审查标准，不新增真实 LLM 调用，不改 CI，不实施 Redis，不替换 SQLite / 工件存储 / InMemoryBus，不执行生产发布。

记录绑定提交：`1e1a49ff9d36b5dd8550c1df630efef78e2f72e7`  
开工基线：`mvp-0.3.41-s3-artifact-store-close` / `95b0021`  
`1e1a49f` 相对 `95b0021` 只新增验收标准文档，运行时未变。

决定人：当前用户  
决定时间：2026-12-29  
决定方式：逐项明确选择。本次决定不由 `--auto-human` / `ScriptedHumanGateway` 代填。  
DeepSeek 参考填写稿只作为参考。本次记录以人类逐项确认结果为准。

## 人工授权

> 授权进入“Redis 幂等/超时存储实施授权记录”。本项只记录，不实施 Redis。若后续另开实施项，仅替换幂等/超时存储；默认仍用 SQLite；Redis 通过配置开关启用。不动工件存储，不动 InMemoryBus，不动状态机/Schema/审查标准。Redis 不可用时明确报错，不静默回退 SQLite。回滚方式：关闭 Redis 开关，回到 SQLite。同一 `workflow_id` 内并行、生产级权限/监控继续暂不实施。生产发布批准保留，但暂不执行。

该授权不等于已经替换幂等/超时存储，不等于已经执行生产发布，不等于质量合格，也不等于风险已消除。

## 逐项决定

| 事项 | 决定 |
|---|---|
| 是否授权进入本授权记录项 | 是，只做只读授权记录，本项不实施 Redis |
| 后续实施范围 | 仅替换幂等/超时存储；默认仍用 SQLite；Redis 通过配置开关启用 |
| 明确不做 | 不动工件存储，不动 InMemoryBus，不动状态机/Schema/审查标准 |
| 失败策略 | Redis 不可用时明确报错，不静默回退 SQLite |
| 回滚方式 | 关闭 Redis 开关，回到 SQLite |
| 其他已解除项 | 同一 `workflow_id` 内并行、生产级权限/监控继续暂不实施 |
| 生产发布 | 批准保留，但暂不执行 |
| 责任人 | 当前用户 |
| 验收标准 | `docs/redis-idempotency-timeout-store-authorization-acceptance.md`，提交 `1e1a49f` |

本项只授权，不实施。真正实施须另开实施项，并先提交该实施项验收标准。

## 当前实际状态

本授权记录落库后，实际状态仍未改变：

- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`，或受控 workflow 显式触发
- 默认 CI：仍不跑真实集成
- 远程 `main`：已删除
- 默认分支：`master`
- 幂等/超时存储：仍为 SQLite
- 工件存储：默认本地 artifacts；S3 仅显式开关启用
- 总线：仍为 `InMemoryBus`
- 生产发布：批准保留，但暂不执行

## 范围与基线

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.40-s3-artifact-store` / `8ea630e`
- 本项开工基线：`mvp-0.3.41-s3-artifact-store-close` / `95b0021`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`

## 回滚点

- 本项回滚：`mvp-0.3.41-s3-artifact-store-close` / `95b0021`
- 功能回滚：`mvp-0.3.40-s3-artifact-store` / `8ea630e`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 旧 tag 不移动
- 本项不实施 Redis

## 已知限制继续保留

- 授权实施不等于已经实施
- 批准生产发布不等于已经执行生产发布
- 风险接受不等于风险消失
- 漏检不可判定
- 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass
- 受控真实集成进 CI 仍只是一次手动运行成功
- S3 工件存储 Fake/契约测试完成，未在真实 S3 验证
- 只读统计报表仍按本地 artifacts 目录读取
- `ScriptedHumanGateway` 仅测试用，且未用于本次人工授权

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
116 passed, 6 skipped, 1 warning
```

6 个 skipped = 5 个真实 LLM 集成测试 + 1 个真实 S3 集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`，也未设置 `MAS_RUN_S3_INTEGRATION=1`。

## 不能写成

- 已经实施 Redis 幂等/超时存储
- 已经替换 SQLite
- 已经替换 InMemoryBus
- 已经实施同一 workflow 内并行、生产级权限平台或生产监控平台
- 已经执行生产发布
- 质量合格
- 风险已消除
- 真实 S3 已验证
- 存储替换全部完成
- 默认 CI 已覆盖真实闭环
- 核心 pass 路径已稳定 pass

## 后续实施边界

本项通过后，是否开工“Redis 幂等/超时存储”实施项，需另行判定。该实施项必须先提交验收标准，再实施，再单独评审。不得把本授权记录直接当成已经替换存储。生产发布执行也必须单独开项。
