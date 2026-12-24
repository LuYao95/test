# D1 正式评审材料

日期：2026-12-24  
请评审 D1 是否可在限定范围内通过。不要假设未写出的能力已经完成。

建议结论口径：

> D1 已在“同一 Runtime 连续运行、同一 workflow 内串行、跨 workflow 隔离、`workflow_id + message_id` 复合幂等键”的限定范围内实现，可进入评审。

不能写成“多 workflow 并行隔离已完成”或“多进程调度隔离已完成”。

## 1. 范围

做了：

- 多 workflow 隔离
- `workflow_id + message_id` 幂等键

没做：

- 多进程并行调度 / 并行 runner
- Web/IM
- Redis/S3
- 可调度超时
- 删除 `main`

D1 评审通过前，继续禁止上述扩展。D1 通过后是否进入下一项，需另行判定。

## 2. DeepSeek 上次要求补齐的三项

### 2.1 `1 skipped` 原因

```text
SKIPPED [1] tests\test_llm_gateway_contract.py:197: set MAS_RUN_INTEGRATION=1 to run real LLM integration tests
```

这是既有真实 API 集成测试，默认关闭。不是 D1 隔离或幂等用例被跳过。

### 2.2 完成标准与测试对照

见 `docs/d1-acceptance.md` 的“完成标准与测试对照”表。

### 2.3 迁移回滚与异常路径

见 `docs/d1-acceptance.md` 的“迁移回滚与异常路径”。

要点：

- 旧库迁移到 `legacy` 分区
- 新 workflow 不被旧 `message_id` 阻塞
- 再次打开库保持迁移后语义
- 代码回滚到 `a7bd9a8` 时，如本地已有新表，删除 `logs/idempotency.sqlite` 后重建
- 该 sqlite 文件不入库

## 3. 测试

```bash
pytest tests/ -v -rs
```

```text
72 passed, 1 skipped, 1 warning
SKIPPED [1] tests\test_llm_gateway_contract.py:197: set MAS_RUN_INTEGRATION=1 to run real LLM integration tests
```

`1 warning` 来自 `langgraph` 的 `LangChainPendingDeprecationWarning`。

D1 相关测试：

- `tests/test_idempotency_persist.py::test_idempotency_survives_new_store_instance`
- `tests/test_idempotency_persist.py::test_same_message_id_is_isolated_across_workflows`
- `tests/test_idempotency_persist.py::test_legacy_message_id_schema_migrates_without_blocking_new_workflow`
- `tests/test_mock_loop.py::test_duplicate_message_id_is_ignored`
- `tests/test_mock_loop.py::test_same_message_id_in_another_workflow_is_accepted`
- `tests/test_workflow_isolation.py::test_two_workflows_keep_artifacts_audit_and_bus_isolated`
- `tests/test_workflow_isolation.py::test_existing_workflow_id_cannot_be_reused`

Mock 冒烟 `wf-d1-smoke`：`COMPLETED`。

## 4. 回滚

- 运行时基线：`a7bd9a8` / `mvp-0.3.4-real-hardening`
- 旧 tag 不移动
- 未打新的 `real-hardening` tag
- 失败则停止扩展，不进入 Web/IM、Redis/S3、可调度超时

## 5. 请判断

1. D1 是否可以按上述限定范围通过评审？
2. 是否同意：不必补并行 runner，且不得把当前结果外推为多进程并行调度已完成？
3. 是否同意：D1 评审通过前继续禁止 Web/IM、Redis/S3、可调度超时；通过后是否进入下一项需另行判定？
