# 按 workflow_id 的审计统计与治理报表：完成标准与回滚检查点

日期：2026-12-25  
范围：只做按 `workflow_id` 的审计统计与治理报表。只读，基于现有审计日志和 `artifacts/{workflow_id}/`。  
限定：当前 SQLite/本地 artifacts/InMemoryBus 不替换；不同 `workflow_id` 可并行；同一 `workflow_id` 内仍串行。

不做：Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、分布式可调度超时、生产监控平台。

开工前基线：`mvp-0.3.7-timeout-baseline` / `888d158`  
运行时实施提交：`a658e67`  
功能回滚点：`mvp-0.3.6-parallel-runtime` / `d8dc641`  
更早回滚点：`mvp-0.3.5-d1-runtime` / `1bcbf26`，`mvp-0.3.4-real-hardening` / `a7bd9a8` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 按 `workflow_id` 的审计统计与治理报表已在“只读、基于现有审计日志/工件、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内进入评审；是否通过，需以验收对照和测试断言为准。该结论不包含 Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产监控平台或全量质量结论。统计报表通过不自动批准下一项开工。

## 完成标准

1. 能按 `workflow_id` 输出统计：`verdict=fail` 次数、升级 `resolve` 次数、重试次数、`revision_attempt` 分布、首轮 fail 原因分类、误 pass / 误拒 / 漏检标记（如可判定）。
2. 统计结果与现有审计回放一致，有测试断言。
3. 审计日志缺失、损坏、旧版本时能降级报告，不崩溃、不误统计。
4. 报表为只读，不改变任何工件和状态。
5. 输出 JSON 报表，并提供 CLI 查看命令。
6. 不修改状态机、消息信封、Agent Schema、超时表结构。
7. 不新增外部服务依赖。
8. `--auto-human` 仍仅用于测试。真实集成测试继续手动，不默认进 CI。
9. `pytest tests/ -v` 通过，现有 `89 passed, 1 skipped` 不回归，并新增统计测试。
10. 文档写明统计口径、已知限制，不能外推为生产监控或全量质量结论。

## 统计口径

| 指标 | 口径 |
|---|---|
| `verdict=fail` 次数 | 审查事件次数：统计 `artifacts/{workflow_id}/case_review/*.json` 中每一份 `verdict=fail` 的审查工件。多轮修订会累计，不是只看最终 verdict。审计 `message` 事件不含 payload，不能单靠审计回放计数 |
| 升级 `resolve` 次数 | 审计 `human_decision` 且 `decision=resolve`，并且该决策发生在升级裁决路径。澄清阶段的 `resolve` 不计入升级 `resolve` |
| 重试次数 | 审计 `agent_timeout.retry_count` 与 `llm_call.retry_count` 之和。进程重启后不从超时表恢复 `retry_count`，报表只统计审计里已写下的值 |
| `revision_attempt` 分布 | 优先读 `final_report.json` 的 `revision_attempt`；缺失时用 fail 审查次数回退。多 workflow 汇总时按该值计数 |
| 首轮 fail 原因分类 | 取第一份 `verdict=fail` 的审查工件，按 `gaps[].gap_type` 和 `return_items[].reason` 分类 |
| 误 pass | 存在 `verdict=pass` 且存在最终验收 `approve`/`reject` 时可判定；`reject` 记为误 pass。这是治理标记，不是质量结论 |
| 误拒 | 仅当存在 `verdict=fail` 且随后升级裁决 `human_decision=resolve` 时可判定。这是治理标记，不是质量结论 |
| 漏检 | 现有审计与工件没有独立金标准，默认不可判定；字段为 `determinable=false`、`value=null`，不能写成 `0`。只有显式标记字段存在时才报告 |

与审计回放一致：报表中的审计事件计数、`human_decision` 列表、状态转换终点，必须与 `AuditLog.events_for(workflow_id)` 在日志完好时一致。

## 完成标准与测试对照

| 标准 | 证据 |
|---|---|
| 1. 按 workflow 输出上述统计 | `tests/test_audit_reporting.py` |
| 2. 与审计回放一致 | 同一测试对照 `events_for(workflow_id)` |
| 3. 缺失/损坏/旧版本降级 | 损坏行、缺审计、缺字段用例 |
| 4. 只读 | 报表前后审计文件与工件哈希不变 |
| 5. JSON + CLI | `python -m orchestrator.report --workflow-id ...` |
| 6–7. 不改运行时边界、不新增外部服务 | 不改状态机、Schema、信封、超时表；仍用本地文件 |
| 8. 真实集成默认跳过 | 既有 `test_real_llm_integration_skipped_without_key` |
| 9. pytest 通过 | 见评审材料 |
| 10. 口径与限制文档 | `docs/audit-reporting.md` |

## 已知限制

1. 审计 `message` 事件只记录信封元数据，不含 `verdict` payload。`verdict=fail` 必须读审查工件。
2. 漏检没有独立金标准，不能把“未发现漏检”写成质量合格。
3. 误 pass / 误拒只在人类决策与审查结论可对照时判定。
4. 超时表不保存 `attempt`；重启后报表不补算未写入审计的重试。
5. 本项是本地只读汇总，不是生产监控平台。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.7-timeout-baseline` / `888d158`。
2. 功能回滚仍可退到 `mvp-0.3.6-parallel-runtime` / `d8dc641`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. 本地 sqlite、审计日志、artifacts 不入库。
6. 失败时停止扩展 Web/IM、存储替换、同一 workflow 内并行。
