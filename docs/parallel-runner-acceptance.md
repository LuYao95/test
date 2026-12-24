# 并行调度完成标准与回滚检查点

日期：2026-12-24  
范围：只做多进程并行调度 / 并行 runner。  
限定：不同 `workflow_id` 可并行；同一 `workflow_id` 内仍串行；不替换当前存储后端。

不做：Web/IM、Redis/S3、可调度超时、删除 `main`、同一 `workflow_id` 内并行。

开工前基线：`mvp-0.3.5-d1-runtime` / `1bcbf26`  
旧回滚点：`mvp-0.3.4-real-hardening` / `a7bd9a8` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 并行调度已在“不同 `workflow_id` 并行、同一 `workflow_id` 串行、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内通过评审。该结论不包含 Web/IM、Redis/S3、可调度超时、删除 `main`、同一 `workflow_id` 内并行、存储后端替换或全并发安全。并行调度通过不自动批准下一项开工。

> 上述通过结论以本文对照表及对应测试断言为准；不得将“9 项核对”外推为所有并发场景或所有存储后端已覆盖。

## 完成标准

1. 提供多进程并行 runner，不同 `workflow_id` 可并行运行。
2. 同一 `workflow_id` 内仍保持现有串行状态机。
3. 并行时 artifacts、audit、bus、幂等记录按 `workflow_id` 隔离。
4. 同一 workflow 重复 `message_id` 仍忽略；不同 workflow 使用同一 `message_id` 均可接受。
5. 已有或批次内重复的 `workflow_id` 拒绝复用。
6. SQLite 使用 WAL、busy timeout；审计写入使用文件锁，避免未处理的并发写冲突。
7. 旧库迁移成功路径保持；迁移复制后失败时旧表保留，并可再次迁移成功。
8. 不替换 `InMemoryBus`、本地 artifacts、本地 sqlite。
9. `--auto-human` 仍仅用于测试。真实集成测试继续手动，不默认进 CI。
10. `pytest tests/ -v` 通过。

## DeepSeek 要求核对的 9 项

| 核对项 | 证据 |
|---|---|
| 1. 真实多进程并行 | `test_parallel_runner_uses_distinct_processes_and_isolates_two_workflows` 断言两个结果 `pid` 不同；runner 使用 `ProcessPoolExecutor` |
| 2. artifacts/audit/bus/幂等隔离 | 同上：分目录工件、按 workflow 过滤审计、各进程 `bus_history.json` 只含自身 `workflow_id`、sqlite 按 workflow 计数 |
| 3. 并行下同一 `message_id` 跨 workflow 接受 | `test_parallel_same_message_id_accepted_across_workflows` |
| 4. 同一 workflow 内串行 | 同上隔离测试：每个 workflow 的 `state_transition` 从 `INIT` 到 `COMPLETED` |
| 5. SQLite 并发写 | `test_sqlite_concurrent_marks_do_not_raise_lock_errors`：8 个进程并发 mark，journal_mode 为 WAL |
| 6. 审计文件锁并发写 | `test_audit_concurrent_writes_remain_parseable`：40 行均可解析，且按 workflow 各 20 条 |
| 7. 目录独占创建竞争 | `test_workflow_claim_is_exclusive_under_process_race`：同一 `workflow_id` 两个进程只有一个 claim 成功 |
| 8. 并行失败与拒绝复用 | `test_parallel_failure_keeps_sibling_result_and_does_not_reuse_failed_id`：成功 sibling 保留，失败 ID 重试被拒绝 |
| 9. 真实集成默认跳过；`--auto-human` 仅测试 | `test_real_llm_integration_skipped_without_key`；README 写明 `--auto-human` 仅测试；并行 runner 使用 `ScriptedHumanGateway` |

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.5-d1-runtime` / `1bcbf26`。
2. 旧 tag `mvp-0.3.4-real-hardening` 不移动。
3. 不 force push `main`，不删除 `main`。
4. 本地 `logs/idempotency.sqlite` 不入库，必要时删除后重建。
5. 失败时停止扩展 Web/IM、存储替换、可调度超时。
6. 已 claim 的失败 `workflow_id` 不自动重开，重试必须换新 ID。
