# 可调度超时完成标准与回滚检查点

日期：2026-12-24  
范围：只做可调度超时。  
限定：当前 SQLite/本地 artifacts/InMemoryBus 不替换；不同 `workflow_id` 可并行；同一 `workflow_id` 内仍串行。

不做：Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`。

开工前基线：`mvp-0.3.6-parallel-runtime` / `d8dc641`  
旧回滚点：`mvp-0.3.5-d1-runtime` / `1bcbf26`，`mvp-0.3.4-real-hardening` / `a7bd9a8` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 可调度超时已在“本地 SQLite 超时登记、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内有条件通过评审，评审结论与仓库卫生收口完成。该结论不包含 Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、存储后端替换、全并发安全或分布式可调度超时。可调度超时通过不自动批准下一项开工。

## 完成标准

1. 超时登记持久化，键为 `workflow_id + state`。
2. 超时策略可配置，继续使用 `state_timeout_seconds` 和 `timeout_retries`。
3. worker 进入运行态后登记并刷新心跳。
4. 超时先重试 1 次，再升级人工。
5. 超时触发后写审计，workflow 状态可收口。
6. 进程重启后能从持久化登记恢复未完成超时。
7. 并行 runner 下不同 `workflow_id` 的超时互不污染。
8. 同一 `workflow_id` 内仍串行。
9. 超时后 `workflow_id` 仍不可复用；幂等键语义保持。
10. 不替换 SQLite、本地 artifacts、`InMemoryBus`。
11. `--auto-human` 仍仅用于测试。真实集成测试继续手动，不默认进 CI。
12. `pytest tests/ -v` 通过。

## 完成标准与测试对照

| 标准 | 证据 |
|---|---|
| 1. 持久化键 `workflow_id + state` | 表字段：`workflow_id`、`state`、`started_at`、`heartbeat_at`；`test_timeout_schema_records_state_and_heartbeat_fields` |
| 2–4. 可配置、心跳、重试后升级 | `orchestrator.yaml`；`test_agent_timeout_retries_then_escalates` 断言 `agent_timeout`、`retry_count`、升级人工 |
| 5. 超时写审计 | 同上 |
| 6. 重启恢复并 tick | `test_restart_recovers_and_ticks_expired_registration` |
| 7. 并行超时隔离 | `test_parallel_timeout_does_not_pollute_sibling_workflow`；`test_same_state_timeouts_do_not_clear_each_other` |
| 8. 同一 workflow 串行 | 既有状态机与并行 runner 限定 |
| 9. 超时后 workflow_id 不可复用 | 标记是 `artifacts/{workflow_id}/` 目录独占创建，不是超时表；`test_timed_out_workflow_id_cannot_be_reused` |
| 10. 不替换存储 | 仍用本地 sqlite / artifacts / `InMemoryBus` |
| 11. 真实集成默认跳过 | `test_real_llm_integration_skipped_without_key` |
| 12. pytest 通过 | 见评审材料 |

已知限制：超时表不记录 `attempt`。同一进程内重试 1 次后升级，重试次数记在审计 `agent_timeout.retry_count`。进程重启后不恢复 `retry_count`，也不自动重跑 Agent；`tick()` 只报告过期登记。不得声称“重启后仍严格只重试一次”。见 `test_restart_tick_does_not_restore_retry_count_or_rerun_agent`。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.6-parallel-runtime` / `d8dc641`。
2. 旧 tag 不移动。
3. 不 force push `main`，不删除 `main`。
4. 本地 sqlite 不入库，必要时删除后重建。
5. 失败时停止扩展 Web/IM、存储替换、同一 workflow 内并行。
