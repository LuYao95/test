# Redis 幂等/超时存储正式评审结论

结论：Redis 幂等/超时存储本项完全收口。限定范围内有条件通过评审。README 已补记，文档与基线一致。Fake/契约测试完成，未在真实 Redis 验证。

> Redis 幂等/超时存储，本项完全收口：在“仅替换幂等/超时存储、默认仍用 SQLite、Redis 通过配置开关启用、Redis 不可用时明确报错不静默回退、不改工件存储/InMemoryBus/状态机/Schema/审查标准”的限定范围内有条件通过评审。该结论不包含质量合格结论、生产发布执行、同一 `workflow_id` 内并行或生产级权限/监控。本项通过不自动批准下一项开工。Fake/契约测试完成，未在真实 Redis 验证。完全收口只指治理记录和文档收口，不表示真实 Redis 已验证，也不表示存储替换全部完成。

条件：

1. 验收标准先提交：`4c4123e`
2. 实现后提交：`3d53fd7`
3. 结论首次落库前 `HEAD` / `origin/master` 均为 `3d53fd7`，写沟通稿前工作区干净；沟通稿按约定不入库
4. `bd7a670..4c4123e` 仅新增验收标准，运行时未变
5. 默认测试：`125 passed, 7 skipped, 1 warning`，即原有 `116` 加 9 个新增契约测试；7 个 skipped = 5 个真实 LLM + 1 个真实 S3 + 1 个真实 Redis
6. 结论首次落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.44-redis-idempotency-timeout-store`，指向 `815aef7`，旧 tag 不移动
7. 开工前基线 tag `mvp-0.3.43-redis-idempotency-timeout-store-authorization-close` / `bd7a670` 是上一项收口基线，不是本项结论 tag
8. 发布候选基线仍为 `mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
9. README 基线补记：`fac60f2`，docs-only，运行时未变；README 已写当前阶段基线 `mvp-0.3.44-redis-idempotency-timeout-store` / `815aef7`
10. 结论首次落库时曾写“README 基线记录滞后”，该表述只记录补记前历史状态；README 补记后已改为“README 已补记，文档与基线一致”
11. 未设置 `MAS_RUN_REDIS_INTEGRATION=1`，真实 Redis 集成测试默认跳过
12. `1e5bee4` 仍为一次性历史沟通稿存档例外；此后沟通稿不再入库

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/redis-idempotency-timeout-store-acceptance.md`，提交 `4c4123e`
- 实现提交：`3d53fd7`
- 默认测试：`125 passed, 7 skipped, 1 warning`
- 回滚点：`mvp-0.3.43-redis-idempotency-timeout-store-authorization-close` / `bd7a670`
- 功能回滚点：`mvp-0.3.42-redis-idempotency-timeout-store-authorization` / `d629685`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 阶段基线 tag：`mvp-0.3.44-redis-idempotency-timeout-store` / `815aef7`
- README 补记提交：`fac60f2`，docs-only，运行时未变
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 本项未改工件存储、`InMemoryBus`、状态机、消息信封、Agent Schema、审查 prompt、审查标准
- 本项未实施同一 `workflow_id` 内并行、生产级权限平台或生产监控平台
- 本项未执行生产发布

## 实现口径

本次实现完成：

- Redis backend：`orchestrator/redis_store.py`
- 工厂：`create_idempotency_store()`、`create_timeout_scheduler()`
- 契约测试：`tests/test_redis_store.py`，共 10 个，其中 1 个真实 Redis 测试默认跳过
- 说明文档：`docs/redis-idempotency-timeout-store.md`

实现范围：

- 默认 `MAS_RUNTIME_STORE=sqlite`
- 仅显式 `MAS_RUNTIME_STORE=redis` 启用 Redis
- Redis 需要 `MAS_REDIS_URL`
- 显式传入本地 SQLite 路径时仍走 SQLite
- Redis 缺配置或不可用时报错，不静默回退 SQLite
- 凭据不入库、不进日志、不进工件
- 默认 `pytest` 不依赖真实 Redis

当前实际状态：

- 默认运行：Mock
- 默认幂等/超时存储：SQLite
- 真实 Redis：未实际运行
- 工件存储 / `InMemoryBus`：未替换
- 默认工件存储：本地 `artifacts/`
- 真实 S3：未实际运行
- 远程 `main`：已删除
- 默认分支：`master`
- 生产发布：批准保留，但暂不执行

## 通过范围只覆盖

- 可切换 Redis 幂等/超时存储 backend
- 默认 SQLite 不回归
- Fake/契约测试
- 不改工件存储 / `InMemoryBus`
- 不改状态机、Schema、审查标准
- 不执行生产发布

## 已知限制

1. Fake/契约测试完成，未在真实 Redis 验证。
2. 本项只替换幂等/超时存储，不等于工件存储 / `InMemoryBus` 已替换。
3. S3 工件存储 Fake/契约测试完成，未在真实 S3 验证。
4. 只读统计报表仍按本地 artifacts 目录读取。
5. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
6. 受控真实集成进 CI 仍只是一次手动运行成功。
7. `--auto-human` / `ScriptedHumanGateway` 仅测试用。
8. 生产发布批准保留，但暂不执行。

## 不能写成

- 真实 Redis 已验证
- 存储替换全部完成
- 已经替换工件存储 / InMemoryBus
- 已经实施同一 workflow 内并行、生产级权限平台或生产监控平台
- 已经执行生产发布
- 质量合格
- 风险已消除
- 默认 CI 已覆盖真实闭环
- 真实 LLM 已稳定验证
- 核心 pass 路径已稳定 pass

## 后续边界

本项通过后是否进入下一项，需另行判定。其他已解除项继续暂不实施。生产发布仍暂不执行。真实 Redis 验证如需处理，须另开项或在本项限制内补脱敏证据，且补证前不得写成真实 Redis 已验证。

本项完全收口后，仍不得把 Fake/契约测试完成写成真实 Redis 已验证，也不得把本项写成存储替换全部完成。未另开下一项授权前，不得开工同一 `workflow_id` 内并行、生产级权限平台或生产监控平台，不得执行生产发布。
