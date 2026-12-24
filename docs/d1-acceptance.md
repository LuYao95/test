# D1 完成标准与回滚检查点

日期：2026-12-24  
范围：只做多 workflow 隔离和 `workflow_id + message_id` 幂等键。  
不做：Web/IM、Redis/S3、可调度超时、删除 `main`、多进程并行调度。

运行时回滚基线：`mvp-0.3.4-real-hardening` / `a7bd9a8`  
旧 tag 不移动。

评审结论限定为：

> D1 已在“同一 Runtime 连续运行、同一 workflow 内串行、跨 workflow 隔离、`workflow_id + message_id` 复合幂等键”的限定范围内实现，并通过 D1 评审。该结论不包含多进程并行调度、并行 runner、Web/IM、Redis/S3、可调度超时、删除 `main` 等能力。D1 通过不自动批准下一项开工。

## 完成标准

1. 幂等键改为 `(workflow_id, message_id)`。同一 workflow 内重复 `message_id` 忽略；不同 workflow 使用同一 `message_id` 互不影响。
2. 旧幂等库只有 `message_id` 主键时，启动后迁移到新表；历史行进入 `legacy` 分区，只读保留，不阻塞新 workflow。
3. 每个 workflow 使用独立工件目录 `artifacts/{workflow_id}/`。已存在的 `workflow_id` 不得复用，重复提交必须换新 ID。
4. 同一 Runtime 上连续运行两个 workflow 时，工件、审计回放、总线历史按 `workflow_id` 隔离。
5. 同一 `workflow_id` 内仍保持现有串行状态机。
6. `--auto-human` 仍仅用于测试。真实集成测试继续手动，不默认进 CI。
7. `pytest tests/ -v` 通过；新增隔离与幂等测试覆盖上述 1–4。
8. 不把 `.env`、`artifacts/`、`logs/`、完整 `raw_output` 提交进仓库。

## 完成标准与测试对照

| 标准 | 证据 |
|---|---|
| 1. 复合幂等键 | `orchestrator/idempotency.py`；`test_duplicate_message_id_is_ignored`；`test_same_message_id_is_isolated_across_workflows`；`test_same_message_id_in_another_workflow_is_accepted` |
| 2. 旧库迁移 | `test_legacy_message_id_schema_migrates_without_blocking_new_workflow`：迁移后 `legacy` 可读，新 workflow 不被旧 `message_id` 阻塞，再次打开库仍保持该语义 |
| 3. 禁止复用 workflow_id | `test_existing_workflow_id_cannot_be_reused` |
| 4. 跨 workflow 隔离 | `test_two_workflows_keep_artifacts_audit_and_bus_isolated` |
| 5. 同 workflow 串行 | 现有 Mock 主路径测试仍通过，例如 `test_mock_loop_blocked_clarify_fail_revise_pass_accept` |
| 6. 真实集成手动 | `test_real_llm_integration_skipped_without_key` 在未设置 `MAS_RUN_INTEGRATION=1` 时跳过 |
| 7. pytest 通过 | 见下方测试结果 |
| 8. 敏感文件不入库 | `git ls-files` 仅有 `artifacts/.gitkeep`、`logs/.gitkeep` |

## 跳过项与警告

- `1 skipped`：`tests/test_llm_gateway_contract.py::test_real_llm_integration_skipped_without_key`
- 原因：`set MAS_RUN_INTEGRATION=1 to run real LLM integration tests`
- 这是既有真实 API 集成测试，默认关闭，不是 D1 隔离或幂等用例
- `1 warning`：`langgraph` 的 `LangChainPendingDeprecationWarning`，来自第三方库，不是 D1 断言失败

## 迁移回滚与异常路径

1. 迁移在 SQLite 连接上下文中执行；中途失败时该连接回滚，不提交半成品表。
2. 迁移成功后再次打开同一库，不会重复迁移；`legacy` 行继续只读保留。
3. 代码回滚到 `a7bd9a8` 时，旧运行时仍按单列 `message_id` 访问幂等库。若本地已生成新表结构，应删除本地 `logs/idempotency.sqlite` 后重建。该文件不入库。
4. 迁移失败或 D1 验收失败时：停止扩展 Web/IM、存储替换、可调度超时，代码回到 `mvp-0.3.4-real-hardening`。
5. 已完成 workflow 不自动重开；重复提交必须使用新 `workflow_id`。
6. 已知限制：迁移中途失败的连接回滚目前没有独立异常测试名，不写成“所有迁移异常都已覆盖”。

## 回滚检查点

1. 代码回滚：回到 `mvp-0.3.4-real-hardening` / `a7bd9a8`。
2. 旧 tag 不移动，不 force push `main`。
3. 工件只追加；已完成 workflow 不自动重开。
4. 若 D1 失败：停止继续扩展 Web/IM、存储替换、可调度超时。
5. 本地旧 `logs/idempotency.sqlite` 可删除后重建；公开仓库不入库该文件。
6. 多进程并行调度不在 D1 范围，失败时也不把它补进本次回滚范围。

## 验收命令

```bash
pytest tests/ -v -rs
python -m orchestrator.run --doc examples/sample_doc.md --mock --auto-human --workflow-id wf-d1-smoke
```
