# 按 workflow_id 的审计统计与治理报表：实施证据

日期：2026-12-25  
请根据以下证据判断：前置是否完成，该项是否按限定范围实现，是否可以进入正式评审。不要假设未写出的能力已经完成。当前不能写成“审计统计与治理报表已完成”或“生产监控已完成”。

建议口径：

> 按 `workflow_id` 的审计统计与治理报表已在“只读、基于现有审计日志/工件、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内进入评审；是否通过，需以验收对照和测试断言为准。该结论不包含 Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产监控平台或全量质量结论。

## 1. 前置与提交顺序

1. 已打阶段基线 tag：`mvp-0.3.7-timeout-baseline`，指向 `888d158`，已 push
2. 旧 tag 未移动：
   - `mvp-0.3.6-parallel-runtime` / `d8dc641`
   - `mvp-0.3.5-d1-runtime` / `1bcbf26`
   - `mvp-0.3.4-real-hardening` / `a7bd9a8`
3. 未打新的 `real-hardening` tag
4. 本轮也未打 `mvp-0.3.8` 或其他本项基线 tag；是否打 tag 留给评审决定
5. 验收标准先于实现提交：
   - `02ea496` `docs: add audit reporting acceptance criteria and rollback checkpoints`
   - 文件：`docs/audit-reporting-acceptance.md`
6. 实现提交：
   - `c9f46e2` `feat: add read-only workflow audit statistics report`
7. 评审材料提交：`8ae862d` `docs: add audit reporting implementation evidence`
8. 本哈希补记提交后，`HEAD` / `origin/master` 应对齐，工作区应干净

`git show --stat 02ea496`：

```text
docs/audit-reporting-acceptance.md | 76 ++++++++++++++++++++++++++++++++++++++
1 file changed, 76 insertions(+)
```

`git show --stat c9f46e2`：

```text
README.md                     |  15 +-
docs/audit-reporting.md       |  43 +++++
orchestrator/report.py        |  36 ++++
orchestrator/reporting.py     | 404 ++++++++++++++++++++++++++++++++++++++++++
tests/test_audit_reporting.py | 251 ++++++++++++++++++++++++++
5 files changed, 747 insertions(+), 2 deletions(-)
```

实现提交未改：

- `orchestrator/state_machine.py`
- `orchestrator/timeout.py`
- `orchestrator/messages.py`
- `schemas/`
- `agents/`

## 2. 实施范围

做了：

- 只读读取 `logs/audit.jsonl` 和 `artifacts/{workflow_id}/`
- 按 `workflow_id` 输出 JSON 报表
- CLI：`python -m orchestrator.report --workflow-id ...` 与 `--all`
- 统计：`verdict=fail`、升级 `resolve`、重试、`revision_attempt` 分布、首轮 fail 原因、误 pass / 误拒 / 漏检标记（如可判定）
- 审计缺失、损坏、旧版本记录时降级报告
- 报表前后不改审计文件和工件

没做：

- Web/IM
- Redis/S3
- 同一 `workflow_id` 内并行
- 删除 `main`
- 修改状态机、Schema、消息信封、超时表
- 生产监控平台

## 3. 统计口径

详见 `docs/audit-reporting.md` 与 `docs/audit-reporting-acceptance.md`。

- `verdict=fail`：审查事件次数。统计每一份 `verdict=fail` 的 `case_review/*.json`。多轮修订会累计，不是只看最终 verdict。审计 `message` 不含 payload。
- 升级 `resolve`：只统计进入 `ESCALATED` 或 `human_escalation.requested` 之后的 `resolve`。澄清 `resolve` 不计入。
- 重试次数 = 审计已写入的 `agent_timeout.retry_count` + `llm_call.retry_count`。不补算未写入审计的重试。
- 误 pass / 误拒：治理标记，不是质量结论。`verdict=pass` 且最终验收 `reject` 记为误 pass；`verdict=fail` 且升级 `resolve` 记为误拒。
- 漏检：默认 `determinable=false`、`value=null`，不能写成 `0` 或质量合格。

只读断言：`test_report_is_read_only` 比较报表前后审计文件和 artifacts 的 SHA-256，要求不变。

## 4. 测试

在实现提交 `c9f46e2` 上重跑，且该结果在评审材料提交 `8ae862d` 之前取得：

```text
97 passed, 1 skipped, 1 warning
```

新增测试：`tests/test_audit_reporting.py`

- `test_mock_workflow_report_matches_audit_replay`
- `test_escalation_resolve_and_false_reject_are_counted`
- `test_timeout_retry_count_comes_from_audit`
- `test_corrupt_and_missing_audit_degrade_without_crash`
- `test_report_is_read_only`
- `test_summary_keeps_workflow_isolation`
- `test_false_pass_is_determinable_when_final_acceptance_rejects`
- `test_cli_prints_json_report`

真实集成测试继续默认跳过。`--auto-human` 仍仅用于测试。

## 5. 已知限制

1. 审计 `message` 不含 `verdict` payload
2. 漏检默认不可判定，字段为 `null`，不能写成质量合格
3. 超时表不保存 `attempt`；报表不补算未写入审计的重试
4. 本项不是生产监控平台
5. 误 pass / 误拒只是可对照时的治理标记

## 6. 回滚点

- 本项回滚：`mvp-0.3.7-timeout-baseline` / `888d158`
- 功能回滚：`mvp-0.3.6-parallel-runtime` / `d8dc641`

## 7. 继续禁止

- Web/IM
- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 把本项外推为生产监控、全量质量结论、全并发安全或分布式可调度超时已完成

## 8. 请判断

1. 验收标准先提交、实现后提交并 push 后，是否可以按限定范围进入正式评审？
2. 该项是否可以按限定范围通过评审？
3. 本项是否需要另打非 `real-hardening` 基线 tag？
4. 在单独评审通过前，是否继续禁止 Web/IM、Redis/S3、同一 workflow 内并行和删除 `main`？
