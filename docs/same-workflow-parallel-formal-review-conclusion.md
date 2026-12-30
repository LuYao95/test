# 同一 workflow_id 内并行正式评审结论

结论：同一 `workflow_id` 内并行本项完全收口。限定范围内有条件通过评审。README 已补记，文档与基线一致。默认仍串行。

> 同一 `workflow_id` 内并行，本项完全收口：在“默认仍串行、并行通过配置开关启用、失败时明确报错并升级不静默回退串行、默认 serial 业务语义未变、并行仅作用于同一 `workflow_id` 内允许的独立步骤、不动 InMemoryBus/Schema/审查标准、不替换默认 SQLite / 本地 artifacts”的限定范围内有条件通过评审。该结论不包含质量合格结论、生产发布执行、生产级权限/监控，也不表示并发安全已具备或生产 Redis / 生产 S3 已验证。完全收口只指治理记录和文档收口，不表示并发安全已具备，也不表示生产 Redis / 生产 S3 已验证。本项通过不自动批准下一项开工。

条件：

1. 实施验收标准先提交：`3adfdba`
2. 真实 Redis / 真实 S3 前置完全收口：`001f169` / `mvp-0.3.49-real-redis-s3-verification-close`
3. 实现后提交：`71bbae5`
4. 结论首次落库前 `HEAD` / `origin/master` 均为 `71bbae5`，写沟通稿前工作区干净；沟通稿按约定不入库
5. 默认测试：`135 passed, 7 skipped, 1 warning`
6. 结论首次落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.50-same-workflow-parallel`，指向 `0ee0e44`，旧 tag 不移动
7. 开工前基线 tag `mvp-0.3.47-same-workflow-parallel-authorization-close` / `8fe0e91` 是授权收口基线，不是本项结论 tag
8. 前置验证 tag `mvp-0.3.48-real-redis-s3-verification` / `9d5aeb1` 与 close tag `mvp-0.3.49-real-redis-s3-verification-close` / `001f169` 不移动
9. 发布候选基线仍为 `mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
10. README 基线补记：`4438c0d`，docs-only，运行时未变；README 已写当前阶段基线 `mvp-0.3.50-same-workflow-parallel` / `0ee0e44`
11. 结论首次落库时曾写“README 基线记录滞后”，该表述只记录补记前历史状态；README 补记后已改为“README 已补记，文档与基线一致”
12. `graph.invoke` 实现为 `except Exception`，不是只捕 `WorkflowParallelError`；serial 下不写 `same_workflow_parallel_failed`、原样 `re-raise`、不吞异常；parallel 下任何 `Exception` 会先写该审计再 `re-raise`。该实现细节记录为已知偏差/条件，不阻断本项有条件通过
13. `1e5bee4` 仍为一次性历史沟通稿存档例外；此后沟通稿不再入库

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准：`docs/same-workflow-parallel-acceptance.md`，提交 `3adfdba`
- 授权记录：`docs/same-workflow-parallel-authorization.md` / `662a223`
- 实现提交：`71bbae5`
- DeepSeek 分享：`https://chat.deepseek.com/share/xn3oar8lc7q96dazjh`
- 默认测试：`135 passed, 7 skipped, 1 warning`
- 回滚点：`mvp-0.3.47-same-workflow-parallel-authorization-close` / `8fe0e91`
- 功能回滚点：`mvp-0.3.46-same-workflow-parallel-authorization` / `3ef6151`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 阶段基线 tag：`mvp-0.3.50-same-workflow-parallel` / `0ee0e44`
- README 补记提交：`4438c0d`，docs-only，运行时未变
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 本项未改 `InMemoryBus`、Schema、审查标准
- 本项未替换默认 SQLite / 本地 artifacts
- 本项未执行生产发布

## 人工确认

- 决定人：当前用户
- 决定时间：2026-12-30
- 决定方式：逐项明确选择
- 非 `--auto-human` / `ScriptedHumanGateway` 代填
- 下一步：先落库正式评审结论，再打非 `real-hardening` tag，再 docs-only 补记 README 与完全收口口径

该确认不等于并发安全已具备，不等于生产 Redis / 生产 S3 已验证，也不等于已经执行生产发布。

## 实现口径

本次实现完成：

- 开关：`MAS_WORKFLOW_PARALLEL=serial|parallel`，默认 `serial`
- 显式传入 `workflow_parallel=serial` 时覆盖环境变量
- 非法开关值失败：`WorkflowParallelConfigError`
- 并行失败明确报错：`WorkflowParallelError`，不静默回退串行
- 模块：`orchestrator/workflow_parallel.py`、`orchestrator/errors.py`
- 状态机：`orchestrator/state_machine.py` 增加写入包装与 invoke 异常包装；serial 早退直接委托原 artifacts
- 测试：`tests/test_same_workflow_parallel.py`
- 说明：`docs/same-workflow-parallel.md`

DeepSeek 已确认：

- 默认 serial 业务语义未变
- `_write_text` / `_write_json` 在 serial 下直接委托原 artifacts
- `_heartbeat_if_running` 仅在 parallel 分支调用，serial 不重复心跳
- `_run_agent` 无 diff；serial 超时路径 `tick → enter → heartbeat → call → leave` 未变
- `_accept`、`_transition`、`_build_graph`、路由、幂等 `seen` 顺序未改
- `graph.invoke` 增加 `try/except Exception` 包装；serial 行为等价，记录为已知实现细节

## 当前实际状态

- 默认运行：Mock
- 同一 `workflow_id`：默认仍串行；仅显式 `MAS_WORKFLOW_PARALLEL=parallel` 启用独立步骤并行
- 不同 `workflow_id`：已有并行 runner
- 幂等/超时存储：默认 SQLite；Redis 仅显式开关启用
- 工件存储：默认本地 artifacts；S3 仅显式开关启用
- 总线：仍为 `InMemoryBus`
- 本机真实 Redis / 本机 S3 兼容服务：前置项已回环验证，不等于生产 Redis / 生产 S3 已验证
- 生产发布：批准保留，但暂不执行

## 通过范围只覆盖

- 可切换的同一 `workflow_id` 内并行路径
- 默认 serial 不回归
- 并行失败明确报错，不静默回退串行
- 并行仅作用于允许的独立步骤（工件写入与超时心跳）
- 不改 `InMemoryBus` / Schema / 审查标准
- 不替换默认 SQLite / 本地 artifacts
- 不执行生产发布

## 已知限制

1. 本项不是并发安全已具备。
2. 并行范围仅独立步骤，依赖阶段仍顺序执行。
3. `graph.invoke` 捕获的是 `Exception`，不是只捕 `WorkflowParallelError`；parallel 下任何 `Exception` 都会写 `same_workflow_parallel_failed`。
4. 本机 Redis / 本机 S3 兼容服务回环验证，不等于生产 Redis / 生产 S3 已验证。
5. 默认存储仍是 SQLite / 本地 artifacts / `InMemoryBus`。
6. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
7. 受控真实集成进 CI 仍只是一次手动运行成功。
8. `--auto-human` / `ScriptedHumanGateway` 仅测试用。
9. 生产发布批准保留，但暂不执行。
10. 结论首次落库时 README 基线记录滞后；该限制只记录补记前历史状态。

## 不能写成

- 并发安全已具备
- 生产 Redis 已验证
- 生产 S3 已验证
- 存储替换全部完成
- 已经替换默认 SQLite / 本地 artifacts / InMemoryBus
- 已经执行生产发布
- 质量合格
- 风险已消除
- 默认 CI 已覆盖真实闭环
- 核心 pass 路径已稳定 pass

## 后续边界

本项通过后是否进入下一项，需另行判定。其他已解除项继续暂不实施。生产发布仍暂不执行。本项完全收口后，仍不得把本项写成并发安全已具备，也不得把本机回环验证写成生产 Redis / 生产 S3 已验证。未另开下一项授权前，不得开工生产级权限平台或生产监控平台，不得执行生产发布。
