# 真实 pass 路径验证结果

## 运行命令

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-real-pass-path
```

## 最终报告

```json
{
  "workflow_id": "wf-real-pass-path",
  "state": "COMPLETED",
  "req_review_status": "blocked",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

## 实际路径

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

没有走通：

```text
CASE_REVIEW pass
→ AWAITING_FINAL_ACCEPTANCE
→ approve
→ COMPLETED
```

## Trace 摘要

- 模型：`deepseek-chat`
- 需求审查：`overall_status=blocked`，Schema 通过
- 三轮用例审查：`verdict=fail`
- 第三轮退回项包括：预期不可判定、时间前置条件不可复现、未登录访问 `/home` 缺少需求依据

## 失败原因

`examples/sample_doc_pass.md` 比原示例更完整，但真实需求审查 Agent 仍判定 `blocked`，理由是失败计数口径、锁定边界、解锁时机等仍可继续追问。

随后审查 Agent 连续 3 轮 `fail`，主要认为：

- 部分预期超出文档明文
- 锁定/会话时间相关前置条件不可复现
- 编写 Agent 补了文档未定义的访问控制场景

按阶段 C 要求，没有为了让模型 `pass` 而放宽 Schema 或改 prompt。

## 结论

真实 `pass` 路径本次未走通。系统按设计升级人工并结束，没有静默通过。后续若继续验证，应先根据诊断决定是否再收紧示例文档，而不是改校验规则。
