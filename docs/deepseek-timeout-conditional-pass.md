# 可调度超时有条件通过落库说明

日期：2026-12-25  
请根据以下材料确认：你上次提出的 3 个通过条件是否已处理，以及有条件通过结论是否可以维持。不要假设未写出的能力已经完成。当前未开工下一项。

## 1. 评审材料已提交

你上次看到材料写“补本评审材料前工作区干净”，因此认为评审文档尚未落库。之后已提交并 push：

- 提交：`58e47a6` `docs: add timeout review evidence and boundary tests`
- 文件：`docs/deepseek-timeout-review.md`

## 2. 重启后的重试语义

核对结果：当前做不到“重启后仍严格只重试一次”。

- 同一进程内：`TimeoutScheduler.call()` 先重试 1 次，再升级人工
- 重试次数写入审计 `agent_timeout.retry_count`
- 超时表不保存 `attempt`
- 进程重启后不从审计恢复 `retry_count`
- 重启后不自动重跑 Agent
- `tick()` 只恢复并报告过期登记，写 `state_timeout` 审计

已补测试：`test_restart_tick_does_not_restore_retry_count_or_rerun_agent`

当前测试：

```text
89 passed, 1 skipped, 1 warning
```

因此按你的要求记为已知限制，不声称“重启后仍严格只重试一次”。

## 3. 评审结论已落库

正式结论：`docs/timeout-formal-review-conclusion.md`

口径：

> 可调度超时已在“本地 SQLite 超时登记、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内有条件通过评审。该结论不包含 Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、存储后端替换、全并发安全或分布式可调度超时。可调度超时通过不自动批准下一项开工。

## 4. 默认分支

本项材料上次未写默认分支。当前事实：

- GitHub API `default_branch` = `master`
- `main` 未删除
- 关闭证据见 D0 收口记录

## 5. 继续禁止

- Web/IM
- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 把当前结果外推为全并发安全或分布式可调度超时已完成

## 6. 请判断

1. 3 个通过条件是否已处理？
2. 可调度超时有条件通过结论是否可以维持？
3. 下一项是否仍需另行判定？
