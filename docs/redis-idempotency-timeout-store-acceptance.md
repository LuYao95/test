# Redis 幂等/超时存储：完成标准与回滚检查点

日期：2026-12-29  
范围：按已收口授权，为幂等存储和超时调度增加可切换的 Redis backend。默认仍使用 SQLite；Redis 仅通过配置开关启用。  
限定：不改状态机、消息信封、Agent Schema、审查 prompt、审查标准；不替换工件存储；不替换 `InMemoryBus`；不实施同一 `workflow_id` 内并行、生产级权限平台或生产监控平台；不执行生产发布。

不做：默认启用 Redis；Redis 不可用时静默回退 SQLite；把凭据、`raw_output`、`llm_traces`、真实用户数据写入公开仓库或日志；替换工件存储 / `InMemoryBus`；同一 `workflow_id` 内并行；生产级权限平台；生产监控平台；生产发布执行；把本项写成存储替换全部完成、质量合格或真实 Redis 已验证，除非真实 Redis 已实际跑通。

开工前基线：`mvp-0.3.43-redis-idempotency-timeout-store-authorization-close` / `bd7a670`  
功能回滚点：`mvp-0.3.42-redis-idempotency-timeout-store-authorization` / `d629685`  
授权记录：`docs/redis-idempotency-timeout-store-authorization.md` / `fabfb67`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
不打新的 `real-hardening` tag。

评审结论口径：

> Redis 幂等/超时存储已在“仅替换幂等/超时存储、默认仍用 SQLite、Redis 通过配置开关启用、Redis 不可用时明确报错不静默回退、不改工件存储/InMemoryBus/状态机/Schema/审查标准”的限定范围内进入评审；是否通过，需以验收对照和实现证据为准。该结论不包含质量合格结论、生产发布执行、同一 `workflow_id` 内并行或生产级权限/监控。本项通过不自动批准下一项开工。授权实施不等于已经实施；本验收标准提交时 SQLite 仍未替换。若未实际运行真实 Redis，只能写 Fake/契约测试完成，不能写真实 Redis 已验证。

## 完成标准

1. 本验收标准先提交，再改运行时。
2. 现有 SQLite `IdempotencyStore` 与 `TimeoutScheduler` 行为保持默认，不回归。
3. 增加可切换 Redis backend；配置开关建议为 `MAS_RUNTIME_STORE=sqlite|redis`，默认 `sqlite`。
4. Redis 启用后，同一 `workflow_id` 内重复 `message_id` 仍被忽略，不同 `workflow_id` 互不影响。
5. Redis 启用后，超时登记、心跳、离开和重启恢复语义与现有 SQLite 路径一致。
6. Redis URL/主机/端口/DB 通过配置或环境变量提供。
7. Redis 凭据不入库、不进日志、不进工件。
8. Redis 不可用或配置缺失时明确报错，不静默回退 SQLite。
9. 显式传入本地 SQLite 路径时，测试仍走 SQLite，避免被 Redis 开关污染。
10. 默认 `pytest` 不依赖真实 Redis；Redis 契约测试可用 Fake/本地替身。
11. 真实 Redis 集成测试默认跳过，只有显式开关才跑。
12. 默认测试不回归；新增测试后，原有默认套件仍全部通过，真实 LLM / 真实 S3 仍跳过。
13. 文档写明：本项不是质量合格结论，不是生产发布执行，也不是存储替换全部完成。
14. 记录文档不含 API Key、Redis 凭据、`raw_output`、`llm_traces`。
15. 回滚方式：关闭 Redis 开关，回到 SQLite。
16. 此后沟通稿不再入库。

## 已知限制

1. 授权实施不等于已经实施。
2. 未实际运行真实 Redis 时，不能写成真实 Redis 已验证。
3. 本项只替换幂等/超时存储，不等于工件存储 / `InMemoryBus` 已替换。
4. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
5. 受控真实集成进 CI 仍只是一次手动运行成功。
6. S3 工件存储 Fake/契约测试完成，未在真实 S3 验证。
7. `--auto-human` / `ScriptedHumanGateway` 仅测试用。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.43-redis-idempotency-timeout-store-authorization-close` / `bd7a670`。
2. 功能回滚仍可退到 `mvp-0.3.42-redis-idempotency-timeout-store-authorization` / `d629685`。
3. 运行时回滚：关闭 Redis 开关，回到 SQLite。
4. 旧 tag 不移动。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、Redis 凭据、脱敏样本不入库。
6. 失败时停止替换存储、停止实施任何其他被解除项、停止执行生产发布。
7. 本验收标准提交前，不改运行时。
