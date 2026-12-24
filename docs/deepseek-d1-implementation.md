# D1 实施证据

日期：2026-12-24  
请根据以下证据判断：D1 是否按限定范围完成，是否可以进入评审。不要假设未写出的能力已经完成。

范围限定：只做多 workflow 隔离和 `workflow_id + message_id` 幂等键。  
未做：Web/IM、Redis/S3、可调度超时、删除 `main`、多进程并行调度。

## 1. D0 表述已按上次判定收紧

- 结论改为：`D0 收口完成，可进入阶段 D 的 D1 实施；阶段 D 其余范围不并行开工。`
- 默认分支关闭仅表示切换到 `master`；`origin/main` 仍保留
- D1 完成标准与回滚检查点见 `docs/d1-acceptance.md`

## 2. 实现要点

- 幂等表主键改为 `(workflow_id, message_id)`
- 旧库只有 `message_id` 时迁移到新表，历史行进入 `legacy` 分区，不阻塞新 workflow
- 同一 workflow 重复 `message_id` 仍忽略
- 不同 workflow 使用同一 `message_id` 均可接受
- 已存在的 `workflow_id` 拒绝复用
- 审计回放和总线历史可按 `workflow_id` 过滤
- 同一 `workflow_id` 内仍是串行状态机

## 3. 测试

```text
72 passed, 1 skipped, 1 warning
```

新增覆盖：

- `tests/test_idempotency_persist.py::test_same_message_id_is_isolated_across_workflows`
- `tests/test_idempotency_persist.py::test_legacy_message_id_schema_migrates_without_blocking_new_workflow`
- `tests/test_mock_loop.py::test_same_message_id_in_another_workflow_is_accepted`
- `tests/test_workflow_isolation.py::test_two_workflows_keep_artifacts_audit_and_bus_isolated`
- `tests/test_workflow_isolation.py::test_existing_workflow_id_cannot_be_reused`

Mock 冒烟：

```bash
python -m orchestrator.run --doc examples/sample_doc.md --mock --auto-human --workflow-id wf-d1-smoke
```

```json
{
  "workflow_id": "wf-d1-smoke",
  "state": "COMPLETED"
}
```

## 4. 回滚

- 运行时基线仍为 `a7bd9a8` / `mvp-0.3.4-real-hardening`
- 旧 tag 未移动
- 未打新的 `real-hardening` tag
- 失败时回退到上述基线，不继续扩展 Web/IM、存储替换、可调度超时

## 5. 请判断

1. D1 是否可以视为“隔离 + 幂等键”已按限定范围实现？
2. 当前“同 Runtime 连续运行隔离、未做多进程并行调度”是否符合 D1，还是必须补并行 runner？
3. 是否同意在 D1 评审通过前，继续禁止 Web/IM、Redis/S3、可调度超时？
