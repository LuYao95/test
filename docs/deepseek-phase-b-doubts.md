# 阶段 B 两个疑点确认

对应 DeepSeek 分享：[阶段 B 验收回复](https://chat.deepseek.com/share/9ixi2tt07jz8d6pryc)

DeepSeek 判断阶段 B 基本通过，但要求先确认两个疑点。下面按本地完整文件核对后的结果整理。

## 疑点 1：展示的 `raw_output` 不完整，完整文件是否真的通过 Schema？

**结论：上次贴出的 `raw_output` 是展示截断，不是真实输出缺字段。完整文件都通过了 Schema。**

核对对象：`artifacts/wf-report-real/llm_traces/`，共 7 个文件。

核对方法：

1. 读取每个 trace 的完整 `raw_output`
2. 解析为 JSON
3. 调用现有 `SchemaValidator.validate_agent_output()`

结果：7 个文件全部 `validation_result=passed`，并且本地再次校验全部 `schema_ok`。

| 文件 | 角色 | 完整字段 | 关键内容 |
|---|---|---|---|
| `requirement_reviewer-20261223T081439029886Z.json` | 需求审查 | `schema_version`, `agent_role`, `review_id`, `doc_ref`, `overall_status`, `issues`, `blocking_count`, `major_count`, `minor_count`, `clarification_questions`, `unverified_assumptions` | `issues=5`，`clarification_questions=5`，`unverified_assumptions=3` |
| `test_case_writer-20261223T081503127020Z.json` | 用例编写第 1 轮 | `schema_version`, `agent_role`, `generation_status`, `doc_ref`, `case_set_ref`, `assumptions_used`, `cases`, `traceability_matrix`, `coverage_summary` | `cases=19`，首条用例含 `requirement_refs`、`priority`、`coverage_type`、`preconditions`、`steps`、`expected_results`、`test_data`、`assumption_flags` |
| `test_case_writer-20261223T081550876518Z.json` | 用例编写第 2 轮 | 同上 | `cases=19`，字段完整 |
| `test_case_writer-20261223T081657234172Z.json` | 用例编写第 3 轮 | 同上 | `cases=19`，字段完整 |
| `test_case_reviewer-20261223T081523275113Z.json` | 用例审查第 1 轮 | `schema_version`, `agent_role`, `review_id`, `reviewed_case_set_ref`, `doc_ref`, `verdict`, `coverage_matrix`, `gaps`, `defects`, `redundancies`, `return_items`, `human_escalation_reason` | `verdict=fail`，`coverage_matrix=5`，`gaps=5`，`defects=11`，`return_items=14` |
| `test_case_reviewer-20261223T081614179135Z.json` | 用例审查第 2 轮 | 同上 | `verdict=fail`，`coverage_matrix=4`，`gaps=4`，`defects=13`，`return_items=11` |
| `test_case_reviewer-20261223T081719473796Z.json` | 用例审查第 3 轮 | 同上 | `verdict=fail`，`coverage_matrix=4`，`gaps=3`，`defects=7`，`return_items=8` |

因此：

- 上次材料里的 3 个 `raw_output` 样例是摘要，不是完整原文
- 完整原文保存在上述 trace 文件中
- Schema 校验与验收材料一致，没有出现“输出不完整却校验通过”的情况

## 疑点 2：真实模式没有验证 `pass` 路径

**结论：这个疑点成立。真实模式目前只验证了 fail / 修订 / 升级路径，没有端到端跑通过 `pass`。**

真实运行 `wf-report-real` 的最终报告：

```json
{
  "workflow_id": "wf-report-real",
  "state": "COMPLETED",
  "req_review_status": "blocked",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

实际路径是：

```text
需求审查 blocked
→ 人工澄清
→ 用例编写 draft_ready
→ 审查 fail
→ 修订 3 轮
→ 仍 fail
→ 升级人工 resolve
→ COMPLETED
```

三轮审查结论都是 `fail`：

| 轮次 | 审查文件 | verdict | return_items |
|---|---|---|---|
| 1 | `case_review/review-cs-001-v1.json` | `fail` | 14 |
| 2 | `case_review/review-cs-001-v2-001.json` | `fail` | 11 |
| 3 | `case_review/review-cs-001-v3-001.json` | `fail` | 8 |

没有出现：

```text
verdict=pass
→ AWAITING_FINAL_ACCEPTANCE
→ 人工 approve
→ COMPLETED
```

补充说明：

- Mock 模式已经走过 `pass → approve → COMPLETED`，例如 `wf-report-mock`
- FakeLLM 契约测试覆盖了合法输出和失败升级
- 但真实 `deepseek-chat` 还没有端到端验证过 `pass` 路径

这不否定阶段 B 已验证的“不静默通过”和“失败升级”，但真实 `pass` 路径仍待补验。

## 可直接回贴给 DeepSeek 的文本

```text
两个疑点已按完整文件核对，结果如下。

疑点 1：上次贴出的 raw_output 是展示截断，不是真实输出缺字段。
已对 artifacts/wf-report-real/llm_traces/ 下 7 个文件重新解析完整 raw_output，并调用 SchemaValidator.validate_agent_output()。
7 个文件全部 validation_result=passed，本地再次校验全部 schema_ok。

- 需求审查完整字段包含 issues、clarification_questions、unverified_assumptions；issues=5
- 三轮用例编写都有完整 cases、traceability_matrix、assumptions_used；每轮 cases=19，首条用例字段完整
- 三轮用例审查都有 coverage_matrix、gaps、defects、return_items、human_escalation_reason
- 三轮 verdict 都是 fail，return_items 分别为 14、11、8

因此不存在“真实输出缺 required 字段却 Schema 通过”的问题。

疑点 2：成立。真实模式没有验证 pass 路径。
wf-report-real 最终报告为：
req_review_status=blocked
generation_status=draft_ready
verdict=fail
human_decision=resolve
revision_attempt=3

真实路径是 fail → 修订 3 轮 → 仍 fail → 升级人工 resolve → COMPLETED。
没有走过 pass → AWAITING_FINAL_ACCEPTANCE → approve → COMPLETED。
Mock 模式走过 pass 路径，FakeLLM 也测过，但真实 deepseek-chat 还没有端到端验证 pass。

请根据以上确认，判断是否可以进入阶段 C。
```
