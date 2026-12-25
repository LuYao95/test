# 按 workflow_id 的审计统计与治理报表正式评审结论

结论：按 `workflow_id` 的审计统计与治理报表本项收口完成。限定范围内有条件通过评审，评审结论、阶段基线 tag 与仓库卫生项已关闭。

> 按 `workflow_id` 的审计统计与治理报表已在“只读、基于现有审计日志/工件、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内有条件通过评审。该结论不包含 Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产监控平台或全量质量结论。统计报表通过不自动批准下一项开工。

条件：

1. `8ae862d` 及补记提交 `690d73c` 已 push；落库前 `HEAD` / `origin/master` 均为 `690d73c`，工作区干净
2. 最终 HEAD `690d73c` 重跑 `pytest tests/ -v -rs`：`97 passed, 1 skipped, 1 warning`
3. 报表口径按 `docs/audit-reporting.md` 和 `docs/audit-reporting-acceptance.md` 落库
4. 本结论落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.8-audit-reporting`，指向 `78a9938`，旧 tag 不移动
5. 最终确认稿已 docs-only 提交：`21bf90f`；其后运行时未变

本结论依据 DeepSeek 对 `docs/deepseek-audit-reporting-implementation.md` 的判定落库。实现侧不能直接与 DeepSeek 对话。

## 评审依据

- 完成标准与对照：`docs/audit-reporting-acceptance.md`，提交 `02ea496`
- 实现提交：`c9f46e2` `feat: add read-only workflow audit statistics report`
- 评审材料：`docs/deepseek-audit-reporting-implementation.md`，提交 `8ae862d`
- 哈希补记：`690d73c`
- 测试：最终 HEAD `690d73c` 上 `97 passed, 1 skipped, 1 warning`
- 回滚点：`mvp-0.3.7-timeout-baseline` / `888d158`
- 功能回滚点：`mvp-0.3.6-parallel-runtime` / `d8dc641`
- 更早回滚点：`mvp-0.3.5-d1-runtime` / `1bcbf26`，`mvp-0.3.4-real-hardening` / `a7bd9a8`
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 实现未改 `orchestrator/state_machine.py`、`orchestrator/timeout.py`、`orchestrator/messages.py`、`schemas/`、`agents/`

## 通过范围只覆盖

- 只读读取 `logs/audit.jsonl` 和 `artifacts/{workflow_id}/`
- 按 `workflow_id` 输出 JSON 报表
- CLI：`python -m orchestrator.report --workflow-id ...` 与 `--all`
- 统计 `verdict=fail`、升级 `resolve`、重试、`revision_attempt` 分布、首轮 fail 原因、误 pass / 误拒 / 漏检标记（如可判定）
- 审计缺失、损坏、旧版本时降级报告
- 报表前后不改审计文件和工件
- 当前 SQLite / 本地 artifacts / `InMemoryBus` 不替换
- 不同 `workflow_id` 并行、同一 `workflow_id` 串行

## 报表口径

- `verdict=fail` 是审查事件次数，多轮修订累计，不是最终 verdict
- 升级 `resolve` 只统计进入 `ESCALATED` 或 `human_escalation.requested` 之后的 `resolve`；澄清 `resolve` 不计入
- 重试只统计审计已写入的 `agent_timeout.retry_count` + `llm_call.retry_count`，不补算未写入审计的重试
- 误 pass / 误拒是可对照时的治理标记，不是质量结论。`verdict=fail` 且升级 `resolve` 记为误拒，只表示审查 fail 与升级放行可对照，不等于人工判定该 fail 为误拒
- 漏检默认 `determinable=false`、`value=null`，不能写成 `0` 或质量合格

## 已知限制

1. 审计 `message` 不含 `verdict` payload
2. 漏检默认不可判定，不能写成质量合格
3. 超时表不保存 `attempt`；报表不补算未写入审计的重试
4. 本项不是生产监控平台
5. 误 pass / 误拒只是可对照时的治理标记

## 不能写成

- 审计统计与治理报表已完成
- 生产监控已完成
- 全量质量结论已完成
- 漏检为 0 或质量合格
- 误 pass / 误拒等于人工质量判定

## 继续禁止

- Web/IM
- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 把当前结果外推为生产监控、全量质量结论、全并发安全或分布式可调度超时已完成

本项通过后是否进入下一项，需另行判定。
