# 可调度超时实施证据

日期：2026-12-24  
请根据以下证据判断：前置是否完成，可调度超时是否按限定范围实现，是否可以进入评审。不要假设未写出的能力已经完成。

## 1. 前置

- 已提交未提交流程文档：`d8dc641` `docs: add parallel-runner process evidence and next-item request`
- 已打阶段基线 tag：`mvp-0.3.6-parallel-runtime`，指向 `d8dc641`
- 旧 tag 未移动：
  - `mvp-0.3.5-d1-runtime` / `1bcbf26`
  - `mvp-0.3.4-real-hardening` / `a7bd9a8`
- 未打新的 `real-hardening` tag
- 已先写验收标准：`docs/timeout-acceptance.md`

## 2. 实施范围

做了：

- 超时登记持久化到本地 `timeouts.sqlite`，键为 `workflow_id + state`
- 进入运行态后登记并刷新心跳
- 进程重启后可恢复未完成超时登记
- `leave` 后清除登记
- 超时仍先重试 1 次，再升级人工
- 并行 runner 下不同 `workflow_id` 超时互不污染
- 超时后的 `workflow_id` 仍不可复用
- SQLite 打开增加 locked 重试，避免并行初始化时未处理锁失败

没做：

- Web/IM
- Redis/S3
- 同一 `workflow_id` 内并行
- 删除 `main`
- 存储后端替换

## 3. 测试

```text
86 passed, 1 skipped, 1 warning
SKIPPED [1] tests\test_llm_gateway_contract.py:197: set MAS_RUN_INTEGRATION=1 to run real LLM integration tests
```

新增测试：

- `tests/test_schedulable_timeout.py::test_timeout_registration_survives_new_scheduler_instance`
- `tests/test_schedulable_timeout.py::test_restart_recovers_and_ticks_expired_registration`
- `tests/test_schedulable_timeout.py::test_timeout_leave_clears_persisted_registration`
- `tests/test_schedulable_timeout.py::test_parallel_timeout_does_not_pollute_sibling_workflow`
- `tests/test_schedulable_timeout.py::test_timed_out_workflow_id_cannot_be_reused`

Mock 冒烟 `wf-timeout-smoke`：`COMPLETED`。

既有超时测试仍通过：

- `tests/test_timeout.py::test_tick_timeouts_reports_expired_running_state`
- `tests/test_timeout.py::test_agent_timeout_retries_then_escalates`

## 4. 回滚

- 本项失败回退到 `mvp-0.3.6-parallel-runtime` / `d8dc641`
- 旧 tag 不移动
- 本地 sqlite 不入库

## 5. 请判断

1. 前置：流程文档提交、并行调度新 tag、超时验收标准是否可以视为完成？
2. 可调度超时是否可以按限定范围进入评审？
3. 是否继续禁止 Web/IM、Redis/S3、同一 workflow 内并行和删除 `main`？
