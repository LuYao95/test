# 同一 workflow_id 内并行实施授权记录正式评审结论

结论：同一 `workflow_id` 内并行实施授权记录本项完全收口。限定范围内有条件通过评审。README 已补记，文档与基线一致。同一 `workflow_id` 仍串行。

> 同一 `workflow_id` 内并行实施授权记录，本项完全收口：在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前默认 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内有条件通过评审。该结论不包含实施同一 `workflow_id` 内并行、功能改造、CI 改造、质量合格结论、生产发布执行或生产级权限/监控。本项通过不自动批准下一项开工。授权实施同一 `workflow_id` 内并行不等于已经实施。完全收口只指治理记录和文档收口，不表示已经实施同一 `workflow_id` 内并行。

条件：

1. 验收标准先提交：`1e1089b`
2. 人工授权记录后提交：`662a223`
3. 结论首次落库前 `HEAD` / `origin/master` 均为 `662a223`，写沟通稿前工作区干净；沟通稿按约定不入库
4. 记录绑定 `1e1089b`；`27fbc33..1e1089b` 仅新增验收标准，运行时未变
5. `1e1089b..662a223` 仅新增授权记录，运行时未变
6. 默认测试：`125 passed, 7 skipped, 1 warning`
7. 结论首次落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.46-same-workflow-parallel-authorization`，指向 `3ef6151`，旧 tag 不移动
8. 开工前基线 tag `mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33` 是上一项收口基线，不是本项结论 tag
9. 发布候选基线仍为 `mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
10. README 基线补记：`95090eb`，docs-only，运行时未变；README 已写当前阶段基线 `mvp-0.3.46-same-workflow-parallel-authorization` / `3ef6151`
11. 结论首次落库时曾写“README 基线记录滞后”，该表述只记录补记前历史状态；README 补记后已改为“README 已补记，文档与基线一致”
12. 授权记录中的默认串行、配置开关、失败报错并升级、回滚关闭开关，是未来实施项约束，不是本项已实现能力
13. 真实 Redis / 真实 S3 未验证；默认仍是 SQLite / 本地 artifacts / `InMemoryBus`。实施并行前须先关闭真实 Redis/S3 验证，或由人类书面接受风险并记录；不能把本项授权当成并发安全已具备
14. `1e5bee4` 仍为一次性历史沟通稿存档例外；此后沟通稿不再入库

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/same-workflow-parallel-authorization-acceptance.md`，提交 `1e1089b`
- 人工授权记录：`docs/same-workflow-parallel-authorization.md`，提交 `662a223`
- 记录绑定提交：`1e1089b`
- 默认测试：`125 passed, 7 skipped, 1 warning`
- 回滚点：`mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`
- 功能回滚点：`mvp-0.3.44-redis-idempotency-timeout-store` / `815aef7`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 阶段基线 tag：`mvp-0.3.46-same-workflow-parallel-authorization` / `3ef6151`
- README 补记提交：`95090eb`，docs-only，运行时未变
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 本项未改运行时代码，未新增真实 LLM 调用
- 本项未改 CI，未实施同一 `workflow_id` 内并行，未改默认串行路径 / `InMemoryBus` / Schema / 审查标准，未执行生产发布

## 人工授权口径

- 决定人：当前用户
- 决定时间：2026-12-29
- 决定方式：逐项明确选择
- 非 `--auto-human` / `ScriptedHumanGateway` 代填
- 人工授权：授权进入同一 `workflow_id` 内并行实施授权记录；本项只记录，不实施同一 `workflow_id` 内并行；若后续另开实施项，仅允许同一 `workflow_id` 内并行；默认仍串行；并行通过配置开关启用；不动默认串行状态机路径，不动 InMemoryBus，不动 Schema/审查标准；同一 `workflow_id` 内并行失败时明确报错并升级，不静默回退串行；回滚方式：关闭并行开关，回到同一 `workflow_id` 串行；生产级权限/监控、真实 Redis/S3 验证继续暂不实施；生产发布批准保留，但暂不执行

逐项决定：

| 事项 | 决定 |
|---|---|
| 是否授权进入本授权记录项 | 是，只做只读授权记录，本项不实施同一 `workflow_id` 内并行 |
| 后续实施范围 | 仅允许同一 `workflow_id` 内并行；默认仍串行；并行通过配置开关启用 |
| 明确不做 | 不动默认串行状态机路径，不动 InMemoryBus，不动 Schema/审查标准 |
| 失败策略 | 同一 `workflow_id` 内并行失败时明确报错并升级，不静默回退串行 |
| 回滚方式 | 关闭并行开关，回到同一 `workflow_id` 串行 |
| 其他已解除项 | 生产级权限/监控、真实 Redis/S3 验证继续暂不实施 |
| 生产发布 | 批准保留，但暂不执行 |
| 责任人 | 当前用户 |

当前实际状态未变：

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
- 真实 Redis / 真实 S3：未验证
- 生产发布：批准保留，但暂不执行

范围与基线：

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.46-same-workflow-parallel-authorization` / `3ef6151`
- 本项开工基线：`mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 本项回滚点：`mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`
- 功能回滚点：`mvp-0.3.44-redis-idempotency-timeout-store` / `815aef7`

已知限制保留：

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

## 通过范围只覆盖

- 只读记录同一 `workflow_id` 内并行实施授权
- 实施范围、明确不做、失败策略、回滚方式、暂不实施项
- 不改运行时
- 不改审查标准
- 不改 CI
- 不实施同一 `workflow_id` 内并行
- 不执行生产发布
- 当前默认 SQLite / 本地 artifacts / `InMemoryBus` 不替换

## 已知限制

1. 授权实施同一 `workflow_id` 内并行不等于已经实施。
2. 批准生产发布不等于已经执行生产发布。
3. 风险接受不等于风险消失。
4. 真实模型输出不稳定。
5. 漏检默认不可判定。
6. 默认 CI 仍不跑真实集成。
7. `--auto-human` / `ScriptedHumanGateway` 仅测试用，且未用于本次人工授权。
8. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
9. S3 工件存储 Fake/契约测试完成，未在真实 S3 验证。
10. Redis 幂等/超时存储 Fake/契约测试完成，未在真实 Redis 验证。
11. 同一 `workflow_id` 内并行依赖并发安全存储；当前真实 Redis/S3 未验证，不能把本项授权当成并发安全已具备。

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
- 并发安全已具备
- 默认 CI 已覆盖真实闭环
- 核心 pass 路径已稳定 pass

## 后续边界

本项通过后是否进入下一项，需另行判定。若申请，下一项只能是“同一 `workflow_id` 内并行”实施项。该实施项必须先提交验收标准，再实施，再单独评审。实施前须先关闭真实 Redis/S3 验证，或由人类书面接受风险并记录。生产发布执行仍需另行单独授权，不能随该实施项执行。

本项完全收口后，仍不得把授权写成已经实施同一 `workflow_id` 内并行。未另开实施项前，不得改默认串行路径，不得实施任何其他被解除项，不得执行生产发布。若申请下一项，只能是“同一 `workflow_id` 内并行”实施项；该实施项必须先提交验收标准，再实施，再单独评审。实施前须先关闭真实 Redis/S3 验证，或由人类书面接受风险并记录。
