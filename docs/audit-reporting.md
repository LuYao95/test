# 按 workflow_id 的审计统计口径与限制

本报表只读现有 `logs/audit.jsonl` 和 `artifacts/{workflow_id}/`，不改状态机、Schema、消息信封或超时表。

## 查看命令

```bash
python -m orchestrator.report --workflow-id wf-xxxx
python -m orchestrator.report --all
```

可覆盖路径：

```bash
python -m orchestrator.report --workflow-id wf-xxxx --audit logs/audit.jsonl --artifacts artifacts
```

## 统计口径

- `verdict=fail` 次数：审查事件次数，统计每一份 `verdict=fail` 的 `case_review/*.json`。多轮修订会累计，不是只看最终 verdict。审计 `message` 事件不含 payload。
- 升级 `resolve` 次数：进入 `ESCALATED` 或出现 `human_escalation.requested` 之后的 `human_decision=resolve`。澄清阶段的 `resolve` 不计入。
- 重试次数：`agent_timeout.retry_count` 与 `llm_call.retry_count` 之和。
- `revision_attempt`：优先 `final_report.json`；缺失时回退为 fail 审查次数。
- 首轮 fail 原因：第一份 fail 审查的 `gaps[].gap_type` 与 `return_items[].reason`。
- 误 pass：存在 `verdict=pass` 且存在最终验收 `approve`/`reject` 时可判定；`reject` 记为误 pass，`approve` 记为未发现误 pass。这是治理标记，不是质量结论。
- 误拒：仅当 `verdict=fail` 且升级裁决 `resolve` 时可判定。这是治理标记，不是质量结论；它只表示审查 fail 与升级放行可对照，不等于人工判定该 fail 为误拒。
- 漏检：没有独立金标准，默认 `determinable=false`、`value=null`，不能写成 `0` 或质量合格。

日志完好时，报表 `replay` 中的事件计数、人类决策列表和状态转换终点应与 `AuditLog.events_for(workflow_id)` 一致。

## 降级

- 审计缺失：仍尝试读取工件，`status=degraded`。
- 审计行损坏：跳过该行，不把损坏行计入统计。
- 旧版本或缺字段：忽略未知事件的业务含义，不崩溃。
- 工件损坏：跳过该工件并记录原因。

## 已知限制

1. 不能把本报表写成生产监控平台。
2. 不能把“漏检不可判定”写成质量合格。
3. 超时表不保存 `attempt`；报表不补算未写入审计的重试。
4. 本项不包含 Web/IM、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。
