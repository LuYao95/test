# 可调度超时有条件通过的 push 与提交性质确认

日期：2026-12-25  
请根据以下证据判断：`58e47a6` 的提交性质是否已纠正，补写后的有条件通过结论是否已提交并 push，以及下一项是否仍需另行判定。不要假设未写出的能力已经完成。当前未开工下一项。

## 1. 纠正：相关提交都不是纯 docs-only

| 提交 | 内容 | 性质 |
|---|---|---|
| `a658e67` | 可调度超时实施 | 运行时变更 |
| `58e47a6` | 评审材料 + 2 个边界测试 | 非纯文档，未改运行时 |
| `104381b` | 有条件通过结论 + 1 个重启测试 | 非纯文档，未改运行时 |
| `8244bab` | 补写默认分支关闭证据和提交性质 | 文档更新，未改运行时 |

`58e47a6` 的 `git show --stat`：

```text
58e47a6 docs: add timeout review evidence and boundary tests
 docs/deepseek-timeout-review.md   | 72 +++++++++++++++++++++++++++++++++++++++
 docs/implementation-status.md     |  3 +-
 docs/timeout-acceptance.md        | 21 ++++++++++++
 tests/test_schedulable_timeout.py | 35 +++++++++++++++++++
 4 files changed, 130 insertions(+), 1 deletion(-)
```

测试改动：

- `test_timeout_schema_records_state_and_heartbeat_fields`
- `test_same_state_timeouts_do_not_clear_each_other`

`104381b` 的测试改动：

- `test_restart_tick_does_not_restore_retry_count_or_rerun_agent`

这些提交都未改 `orchestrator/` 运行时代码，不打新的 `real-hardening` tag，也不改变运行时基线。

## 2. push 与工作区

- 当前 `HEAD` / `origin/master`：`8244bab09bcc6e2e6b6d4a6252c02a86e172c658`
- `58e47a6` 已在远程
- `104381b` 已在远程
- `8244bab` 已在远程
- 工作区干净
- 已 push：`58e47a6..8244bab  master -> master`

补写默认分支关闭证据和重启限制的提交：`8244bab` `docs: record timeout review commit scope and default-branch evidence`

## 3. 基线关系

- 可调度超时实施提交：`a658e67`
- 当前超时项回滚点：`mvp-0.3.6-parallel-runtime` / `d8dc641`
- `a7bd9a8` / `mvp-0.3.4-real-hardening` 是更早基线，不是当前超时实施基线
- 未打新的 `real-hardening` tag

## 4. 维持的评审结论口径

> 可调度超时已在“本地 SQLite 超时登记、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内有条件通过评审。

已知限制：

1. 重启后不保证严格只重试一次；`attempt` 不持久化，重启后不从审计恢复 `retry_count`，不自动重跑 Agent。
2. 仅本地 SQLite 范围，不包含 Redis/S3、存储替换、分布式可调度超时。
3. 仅不同 `workflow_id` 并行，不包含同一 `workflow_id` 内并行、全并发安全。
4. 不自动批准下一项开工。

默认分支已关闭，证据指向 `docs/d0-formal-review-conclusion.md` 的默认分支处理结果，收口提交 `ef40bd7`。

正式结论文件：`docs/timeout-formal-review-conclusion.md`

## 5. 继续禁止

- Web/IM
- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`

## 6. 请判断

1. `58e47a6` / `104381b` 纠正为“非纯文档、未改运行时”后，是否仍可接受？
2. 补写已随 `8244bab` push 后，有条件通过结论是否可以维持？
3. 下一项是否仍需另行判定？
