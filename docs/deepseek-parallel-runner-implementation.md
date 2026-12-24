# 并行调度实施证据

日期：2026-12-24  
请根据以下证据判断：前置是否完成，并行调度是否按限定范围实现，是否可以进入评审。不要假设未写出的能力已经完成。

## 1. 前置

- 已打阶段基线 tag：`mvp-0.3.5-d1-runtime`，指向 `1bcbf26`
- 旧 tag `mvp-0.3.4-real-hardening` 仍指向 `a7bd9a8`，未移动
- 未打新的 `real-hardening` tag
- 已补迁移中途失败测试：`test_legacy_migration_rolls_back_when_copy_fails`
- 该测试只覆盖“复制后失败，旧表保留，并可再次迁移成功”
- 不得写成“所有迁移异常都已覆盖”

## 2. 实施范围

做了：

- 多进程并行 runner：`orchestrator/parallel.py`
- 不同 `workflow_id` 可并行
- 同一 `workflow_id` 内仍串行
- SQLite WAL + busy timeout
- 审计文件锁
- `workflow_id` 目录独占创建，防止并行复用

没做：

- Web/IM
- Redis/S3
- 可调度超时
- 删除 `main`
- 同一 `workflow_id` 内并行
- 存储后端替换

## 3. 测试

```text
76 passed, 1 skipped, 1 warning
SKIPPED [1] tests\test_llm_gateway_contract.py:197: set MAS_RUN_INTEGRATION=1 to run real LLM integration tests
```

新增测试：

- `tests/test_idempotency_persist.py::test_legacy_migration_rolls_back_when_copy_fails`
- `tests/test_parallel_runner.py::test_parallel_runner_isolates_two_workflows`
- `tests/test_parallel_runner.py::test_parallel_runner_rejects_duplicate_workflow_id`
- `tests/test_parallel_runner.py::test_parallel_runner_rejects_existing_workflow_id`

## 4. 回滚

- 本项失败回退到 `mvp-0.3.5-d1-runtime` / `1bcbf26`
- 更早回滚点仍是 `mvp-0.3.4-real-hardening` / `a7bd9a8`
- 本地 sqlite 不入库

## 5. 请判断

1. 前置：D1 新 tag 和迁移异常测试是否可以视为完成？
2. 并行调度是否可以按“不同 workflow 并行、同一 workflow 串行、不替换存储”的限定范围进入评审？
3. 是否继续禁止 Web/IM、Redis/S3、可调度超时和删除 `main`？
