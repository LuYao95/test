# 并行调度完成标准与回滚检查点

日期：2026-12-24  
范围：只做多进程并行调度 / 并行 runner。  
限定：不同 `workflow_id` 可并行；同一 `workflow_id` 内仍串行；不替换当前存储后端。

不做：Web/IM、Redis/S3、可调度超时、删除 `main`、同一 `workflow_id` 内并行。

开工前基线：`mvp-0.3.5-d1-runtime` / `1bcbf26`  
旧回滚点：`mvp-0.3.4-real-hardening` / `a7bd9a8` 不移动。  
不打新的 `real-hardening` tag。

## 完成标准

1. 提供多进程并行 runner，不同 `workflow_id` 可并行运行。
2. 同一 `workflow_id` 内仍保持现有串行状态机。
3. 并行时 artifacts、audit、幂等记录按 `workflow_id` 隔离。
4. 同一 workflow 重复 `message_id` 仍忽略；不同 workflow 使用同一 `message_id` 均可接受。
5. 已有或批次内重复的 `workflow_id` 拒绝复用。
6. SQLite 使用 WAL、busy timeout；审计写入使用文件锁，避免未处理的并发写冲突。
7. 旧库迁移成功路径保持；迁移复制后失败时旧表保留，并可再次迁移成功。
8. 不替换 `InMemoryBus`、本地 artifacts、本地 sqlite。
9. `--auto-human` 仍仅用于测试。真实集成测试继续手动，不默认进 CI。
10. `pytest tests/ -v` 通过。

## 完成标准与测试对照

| 标准 | 证据 |
|---|---|
| 1–3. 多进程并行与隔离 | `tests/test_parallel_runner.py::test_parallel_runner_isolates_two_workflows` |
| 4. 复合幂等键 | 既有 D1 测试，加上并行后对同一 `message_id` 的跨 workflow 写入 |
| 5. 拒绝复用 workflow_id | `test_parallel_runner_rejects_duplicate_workflow_id`；`test_parallel_runner_rejects_existing_workflow_id` |
| 7. 迁移失败回滚 | `test_legacy_migration_rolls_back_when_copy_fails` |
| 10. pytest 通过 | 见实施证据 |

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.5-d1-runtime` / `1bcbf26`。
2. 旧 tag `mvp-0.3.4-real-hardening` 不移动。
3. 不 force push `main`，不删除 `main`。
4. 本地 `logs/idempotency.sqlite` 不入库，必要时删除后重建。
5. 失败时停止扩展 Web/IM、存储替换、可调度超时。
