# 可调度超时有条件通过的补证

日期：2026-12-25  
请根据以下证据判断：`58e47a6` 是否被误称为纯 docs-only，以及有条件通过结论在补写默认分支关闭证据后是否仍可维持。不要假设未写出的能力已经完成。当前未开工下一项。

## 1. `58e47a6` 不是纯 docs-only

```text
58e47a6 docs: add timeout review evidence and boundary tests
 docs/deepseek-timeout-review.md   | 72 +++++++++++++++++++++++++++++++++++++++
 docs/implementation-status.md     |  3 +-
 docs/timeout-acceptance.md        | 21 ++++++++++++
 tests/test_schedulable_timeout.py | 35 +++++++++++++++++++
 4 files changed, 130 insertions(+), 1 deletion(-)
```

测试改动内容：

- 新增 `test_timeout_schema_records_state_and_heartbeat_fields`
- 新增 `test_same_state_timeouts_do_not_clear_each_other`

该提交未改 `orchestrator/` 运行时代码。  
可调度超时实施提交仍是 `a658e67`。  
更早运行时回滚点仍是 `mvp-0.3.6-parallel-runtime` / `d8dc641`。  
`a7bd9a8` 是更早的 `mvp-0.3.4-real-hardening`，不是当前超时实施基线。

## 2. 有条件通过结论提交也含测试

上次落库提交：

```text
104381b docs: record conditional pass for schedulable timeout review
 docs/deepseek-timeout-conditional-pass.md
 docs/implementation-status.md
 docs/timeout-acceptance.md
 docs/timeout-formal-review-conclusion.md
 tests/test_schedulable_timeout.py
```

测试改动：新增 `test_restart_tick_does_not_restore_retry_count_or_rerun_agent`。  
该提交同样未改运行时代码。

## 3. 评审结论已补两行

`docs/timeout-formal-review-conclusion.md` 现已写明：

- 默认分支已关闭，证据指向 `docs/d0-formal-review-conclusion.md` 的“默认分支处理结果”，收口提交 `ef40bd7`
- 重启后重试语义限制已记录：不保证“重启后仍严格只重试一次”

保留限制：

1. 重启后不保证严格只重试一次
2. 仅本地 SQLite 范围
3. 仅不同 workflow 并行
4. 不自动批准下一项

## 4. 继续禁止

- Web/IM
- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`

不打新的 `real-hardening` tag。

## 5. 请判断

1. `58e47a6` 含测试改动、但不改运行时，是否仍可接受为评审材料提交？
2. 补写默认分支关闭证据和重启限制后，有条件通过结论是否可以维持？
3. 下一项是否仍需另行判定？
