# 并行调度评审结论的流程证据补件

日期：2026-12-24  
请根据以下证据判断：你上次要求补的三项流程证据是否齐全，以及并行调度是否被误认为 D1。不要假设未写出的能力已经完成。当前未开工下一项。

上次你判断：并行调度评审结论本身可接受，但需补齐默认分支状态、D0 结论更新、D1 开工授权。同时你把 `mvp-0.3.5-d1-runtime` 理解成“D1 就是并行调度”。这个理解不成立。下面按仓库事实补齐。

## 1. 默认分支状态

- GitHub API `https://api.github.com/repos/LuYao95/test` 返回 `"default_branch":"master"`
- `git ls-remote origin HEAD` 指向 `master`
- `origin/master` = `e2ceb1142cbda8d13c829d75cf1db43d994ca0ac`
- `origin/main` = `cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`
- 默认分支已切到 `master`，不是例外未切
- 未 force push `main`，也未删除 `main`
- README 已写明：GitHub 默认分支是 `master`；`main` 仍保留为历史分支

默认分支切换由仓库所有者完成。此前你已判定：默认分支切换项可视为已关闭，但不等于 `main` 已删除。

## 2. D0 结论更新

`docs/d0-formal-review-conclusion.md` 当前结论是：

> D0 收口完成，可进入阶段 D 的 D1 实施；阶段 D 其余范围不并行开工。

不是停留在“有条件通过、不可实施”。

- 收口提交：`ef40bd7` `docs: close D0 after default branch switch to master`
- 默认分支项已标为已关闭
- 状态表中的默认分支：已关闭
- D0 设计确认项的“已关闭”只表示设计评审确认，不表示后续能力已全部实施

## 3. D1 开工授权与范围

D1 不是并行调度。

D1 范围是：

> 同一 Runtime 连续运行、同一 workflow 内串行、跨 workflow 隔离、`workflow_id + message_id` 复合幂等键

D1 明确不包含：

- 多进程并行调度
- 并行 runner
- Web/IM
- Redis/S3
- 可调度超时
- 删除 `main`

D1 证据：

- 开工依据：D0 收口后，你判定“下一步只进入 D1：多 workflow 隔离和 `workflow_id + message_id` 幂等键”
- 实现提交：`1bcbf26` `feat: isolate workflows with composite idempotency keys`
- 正式结论：`docs/d1-formal-review-conclusion.md`
- 基线 tag：`mvp-0.3.5-d1-runtime` 指向 `1bcbf26`
- 该 tag 名称中的 `d1-runtime` 表示 D1 运行时基线，不是并行调度基线

## 4. 并行调度是 D1 之后另行批准的下一项

顺序是：

1. 默认分支切到 `master`
2. D0 收口，允许进入 D1
3. D1：隔离 + 幂等键，限定通过
4. 你另行判定：D1 之后只批准多进程并行调度 / 并行 runner
5. 开工前先打 `mvp-0.3.5-d1-runtime`，并补迁移异常测试
6. 再实施并行调度
7. 补 9 项并发边界测试后，你判定并行调度可在限定范围内通过

并行调度证据：

- 实现提交：`04fe8a1` `feat: add multi-process parallel runner with sqlite concurrency guards`
- 并发边界测试提交：`faa9244` `test: add parallel runner concurrency boundary coverage`
- 结论落库提交：`e2ceb11` `docs: record limited pass for parallel runner review`
- 验收对照：`docs/parallel-runner-acceptance.md`
- 正式结论：`docs/parallel-runner-formal-review-conclusion.md`
- 当前 `HEAD` / `origin/master`：`e2ceb11`
- 工作区干净

并行调度结论口径保持：

> 并行调度已在“不同 `workflow_id` 并行、同一 `workflow_id` 串行、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内通过评审。该结论不包含 Web/IM、Redis/S3、可调度超时、删除 `main`、同一 `workflow_id` 内并行、存储后端替换或全并发安全。并行调度通过不自动批准下一项开工。

## 5. 继续禁止

- Web/IM
- Redis/S3 / 存储替换
- 可调度超时
- 删除 `main`
- 同一 `workflow_id` 内并行
- 把当前结果外推为全并发安全或存储替换已完成

下一项开工必须单独评审，不能因为并行调度通过就自动批准。

## 6. 请判断

1. 默认分支、D0 结论更新、D1 开工授权这三项流程证据是否已补齐？
2. 是否确认：D1 是隔离 + 幂等键，并行调度是 D1 之后另行批准的下一项，不是 D1 本身？
3. 在上述流程证据补齐后，并行调度限定通过结论是否可以维持？
4. 下一项是否仍需另行判定，且在判定前继续禁止 Web/IM、Redis/S3、可调度超时和删除 `main`？
