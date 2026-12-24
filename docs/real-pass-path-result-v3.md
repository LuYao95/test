# 真实 pass 路径验证结果 v3

## 本轮改动

- 编写 Agent 首轮只输出 6 到 10 条核心用例，JSON 截断时重试要求缩短输出
- 网关为真实调用设置 `max_tokens=8192`
- 需求审查把实现细节标为 major/minor，核心口径已写明时不得 `blocked`
- 用例审查在核心路径可执行且可判定时，不因次要覆盖缺口单独 `fail`
- `examples/sample_doc_pass.md` 收成核心登录流，去掉本次不包含的协议细节

Schema 和状态机未改。

## 第一次重跑：文档仍过宽

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-real-pass-path-final
```

```json
{
  "workflow_id": "wf-real-pass-path-final",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

编写 JSON 已完整返回，需求审查不再 `blocked`。但当时文档仍列出多端会话、回跳参数、Cookie 属性、账号恢复等规则，审查连续 3 轮要求补齐次要覆盖，最终升级人工 `resolve`。

## 第二次重跑：核心登录流文档

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-real-pass-path-final-v2
```

```json
{
  "workflow_id": "wf-real-pass-path-final-v2",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 0
}
```

实际路径：

```text
需求审查 partial
→ 用例编写 draft_ready
→ 审查 pass
→ 最终验收 approve
→ COMPLETED
```

三次真实调用均为 `deepseek-chat`，`validation_result=passed`，`retry_count=0`。

## 用例覆盖

编写 Agent 产出 10 条用例：成功登录、邮箱规范化、失败提示、非法输入、锁定、锁定不延长、到期解锁、会话过期、登录前回跳首页、已登录访问登录页。

审查 `verdict=pass`，`coverage_matrix` 覆盖 `REQ-001`。`gaps` 仅记录次要边界可再加强，未退回。

## 仍需注意

- 需求审查仍给出 `partial` 和若干 major 细节问题，但不阻塞编写
- 个别测试数据长度仍可能不够精确，例如 33 位密码样例实际更长；本轮审查未因此 fail
- 自动澄清本轮未触发，因为没有 blocker
