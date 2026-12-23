# DeepSeek 确认项答复

对应分享对话：[目前本地输入了命令并通过了](https://chat.deepseek.com/share/iy2ret2gx632df3ney)

DeepSeek 在确认 Mock 命令跑通后，要求补充 3 件事，用来判断下一步是接真实模型，还是先补运行时加固。下面按本地实际结果作答。

## 1. 真实 LLM 是否已接？还是三个 Agent 仍返回 Mock 数据？

仍是 Mock。三个 Agent 目前都走 `MockAgents`，返回固定 JSON，没有调用真实模型。

- `Runtime` 在非 mock 时会直接报错：`真实 LLM 接入属于后续阶段，当前请使用 --mock`
- 配置里只有 `MAS_LLM_*` 环境变量占位，没有真正的模型网关
- 当前运行方式仍是 `--mock`

## 2. 两条命令的实际输出

### `pytest tests/ -v`

结果是 **8 passed, 1 warning**。warning 来自 LangGraph 内部弃用提示，不是失败。

通过的用例：

- `test_mock_loop_blocked_clarify_fail_revise_pass_accept`
- `test_duplicate_message_id_is_ignored`
- `test_three_failed_reviews_escalate_to_human`
- `test_valid_requirement_review_passes`
- `test_requirement_review_rejects_extra_fields`
- `test_pass_with_empty_coverage_matrix_is_rejected`
- `test_fail_with_empty_return_items_is_rejected`
- `test_envelope_requires_payload_fields`

### Mock 全链路

运行命令：

```bash
python -m orchestrator.run --doc examples/sample_doc.md --mock --auto-human
```

输出：

```json
{
  "workflow_id": "wf-fa74cb838c",
  "state": "COMPLETED"
}
```

审计日志和产物显示完整路径是：

```text
blocked
  → clarification.requested / WAITING_CLARIFICATION
  → 编写
  → 审查 fail / REVISION_REQUIRED
  → 修订
  → 审查 pass
  → AWAITING_FINAL_ACCEPTANCE
  → 人工 approve
  → COMPLETED
```

最终报告 `artifacts/wf-fa74cb838c/final_report.json`：

| 字段 | 值 |
|---|---|
| `req_review_status` | `blocked` |
| `generation_status` | `draft_ready` |
| `verdict` | `pass` |
| `human_decision` | `approve` |
| `revision_attempt` | `1` |

对应产物包括需求审查、澄清记录、两版用例、两轮审查、人工验收和最终报告。

## 3. 推理层约束是否生效

会拒绝。人为构造 `verdict=pass` 但 `coverage_matrix=[]` 时，Schema 校验会失败。

- 测试 `test_pass_with_empty_coverage_matrix_is_rejected` 已通过
- 测试 `test_fail_with_empty_return_items_is_rejected` 已通过
- 校验在 `SchemaValidator.validate_agent_output()` 中执行，不只依赖 JSON Schema 的 `minItems`

## 补充说明

这两点不影响上述 3 个确认项的结论，但会影响后续阶段划分：

1. **超时调度还没真正跑起来。** `config/orchestrator.yaml` 里有 `state_timeout_seconds: 600`，但编排器代码没有读取或触发超时。
2. **当前目录还不是 git 仓库**，所以还不能打 `mvp-0.1` tag；`docs/implementation-status.md` 当时也还没写。

## 结论

按 DeepSeek 自己的判断标准，这 3 个确认项已经足够进入 **阶段 B：真实 LLM PoC**。

- 真实 LLM：未接入，仍为 Mock
- pytest：全绿
- Mock 主路径：完整跑通
- 空 `coverage_matrix` 的 `pass`：会被拒绝

超时调度属于阶段 C，不必挡在接模型前面。阶段 B 应只改 Agent 调用层，不动已跑通的状态机和 Schema 语义。
