# 可调度超时正式评审结论

结论：可调度超时本项收口完成。限定范围内有条件通过评审，评审结论与仓库卫生项已关闭。

> 可调度超时已在“本地 SQLite 超时登记、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内有条件通过评审，评审结论与仓库卫生收口完成。该结论不包含 Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、存储后端替换、全并发安全或分布式可调度超时。可调度超时通过不自动批准下一项开工。

条件：

1. 评审材料已提交并 push：`58e47a6` `docs: add timeout review evidence and boundary tests`。该提交不是纯 docs-only，同时改了 `tests/test_schedulable_timeout.py`，补表结构字段和同 state 不互相清除测试；未改运行时代码。
2. 重启后的重试语义按已知限制记录，不声称“重启后仍严格只重试一次”
3. 本结论落库，明确通过范围、不能写成、继续禁止和回滚点

本结论依据 DeepSeek 对 `docs/deepseek-timeout-review.md` 的判定落库。实现侧不能直接与 DeepSeek 对话。

## 评审依据

- 完成标准与对照：`docs/timeout-acceptance.md`
- 评审材料：`docs/deepseek-timeout-review.md`
- 测试：`89 passed, 1 skipped, 1 warning`
- 回滚点：`mvp-0.3.6-parallel-runtime` / `d8dc641`
- 更早回滚点：`mvp-0.3.5-d1-runtime` / `1bcbf26`，`mvp-0.3.4-real-hardening` / `a7bd9a8`
- 旧 tag 不移动；本次不打新的 `real-hardening` tag
- 默认分支已关闭：GitHub 默认分支是 `master`，`main` 未删除。关闭证据指向 `docs/d0-formal-review-conclusion.md` 的“默认分支处理结果”，收口提交 `ef40bd7`
- 重启后重试语义限制已记录：不保证“重启后仍严格只重试一次”
- 仓库卫生：`dbcd033` 已提交并 push，工作区干净；未打新的 `real-hardening` tag

## 通过范围只覆盖

- 本地 SQLite 超时登记，键为 `workflow_id + state`
- 字段：`workflow_id`、`state`、`started_at`、`heartbeat_at`
- 进入运行态登记并刷新心跳
- 进程重启后恢复未完成登记，并可 tick 过期项
- `leave` 后清除登记
- 同一进程内超时先重试 1 次，再升级人工，并写 `agent_timeout` 审计
- 不同 `workflow_id` 超时互不污染
- 超时后 `workflow_id` 因 `artifacts/{workflow_id}/` 目录存在而不可复用

## 已知限制

1. 超时表不保存 `attempt`。
2. 同一进程内的“先重试 1 次再升级”由 `TimeoutScheduler.call()` 完成，重试次数写入审计 `agent_timeout.retry_count`。
3. 进程重启后不从审计恢复 `retry_count`，也不会自动重跑 Agent。
4. 重启后 `tick()` 只报告过期登记并写 `state_timeout` 审计，不保证“重启后仍严格只重试一次”。
5. 因此不得声称跨重启的重试计数已经持久化。

## 不能写成

- 可调度超时已完成
- 全并发超时安全
- 分布式可调度超时已完成
- 存储替换后超时也完成
- 重启后仍严格只重试一次

## 继续禁止

- Web/IM
- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 把当前结果外推为全并发安全或分布式可调度超时已完成

可调度超时通过后是否进入下一项，需另行判定。
