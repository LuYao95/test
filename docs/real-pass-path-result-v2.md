# 真实 pass 路径验证结果 v2

## 运行命令

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-real-pass-path-v3
```

说明：`wf-real-pass-path-v2` 因自动澄清校验失败提前升级，未进入编写。随后修正自动回答和示例文档后，重跑为 `wf-real-pass-path-v3`。

## 最终报告

```json
{
  "workflow_id": "wf-real-pass-path-v3",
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

## 本轮已修复

- `--auto-human` 不再用宽泛关键词把“失败计数/跨会话”答成 `/home` 会话
- 答非所问或套话澄清会被拒绝，不进入编写
- 审查 Agent 现在能看到 `clarification_notes` / `clarification_ref`
- 示例文档补了失败计数口径、锁定边界、邮箱字符集、回跳和会话规则

## 仍未走通的原因

1. 需求审查仍判定 `blocked`，继续追问更细的口径冲突和边界。
2. 自动澄清虽不再严重答非所问，但仍有部分问题匹配到不够贴切的固定回答。
3. 第三轮审查 fail 的主要理由变成用例质量问题：步骤不可执行、依赖未定义查询接口、覆盖不足、用例重叠。

按 C+ 要求，没有放宽 Schema，也没有改状态机。若继续收口，应优先把自动澄清改成按 `issue_id` 的完整问答表，并继续收紧文档；不要为了 pass 降低审查标准。
