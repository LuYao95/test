# Redis 幂等/超时存储

本项按已收口授权，为幂等存储和超时调度增加可切换的 Redis backend。默认仍使用 SQLite。它不是工件存储 / `InMemoryBus` 替换，不是生产监控，也不是生产发布执行。

## 开关

- 默认：`MAS_RUNTIME_STORE=sqlite`
- 启用 Redis：`MAS_RUNTIME_STORE=redis`
- Redis 需要：`MAS_REDIS_URL`
- 凭据放在 URL 或标准 Redis 环境变量中，不入库、不进日志、不进工件

测试或显式传入本地 SQLite 路径时，仍使用 SQLite。

## 失败策略

Redis 配置缺失或 backend 不可用时直接报错，不静默回退 SQLite。

## 语义

Redis 启用后：

1. 同一 `workflow_id` 内重复 `message_id` 仍被忽略。
2. 不同 `workflow_id` 互不影响。
3. 超时登记、心跳、离开和重启恢复与现有 SQLite 路径一致。

回滚：把 `MAS_RUNTIME_STORE` 改回 `sqlite`。

## 测试

默认 `pytest` 不依赖真实 Redis。Redis 契约测试使用 Fake client。真实 Redis 集成默认跳过，只有设置 `MAS_RUN_REDIS_INTEGRATION=1` 才跑。

未实际运行真实 Redis 时，只能写 Fake/契约测试完成，不能写真实 Redis 已验证。

## 限制

1. 本项只替换幂等/超时存储，不替换工件存储，也不替换 `InMemoryBus`。
2. 默认超时调度在未显式传入 SQLite 路径时，仍保持现有进程内登记行为；只有显式启用 Redis 才把超时登记写入 Redis。
3. `.env`、`artifacts/`、`logs/`、Redis 凭据、完整 `raw_output` 继续不入库。
4. 本项不是质量合格结论，不是生产发布执行，也不是存储替换全部完成。
