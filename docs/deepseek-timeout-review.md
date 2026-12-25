# 可调度超时正式评审材料

日期：2026-12-25  
请根据以下证据判断：可调度超时是否可以按限定范围通过评审。不要假设未写出的能力已经完成。当前不能写成“可调度超时已完成”或“分布式超时已完成”。

建议口径：

> 可调度超时已在“本地 SQLite 超时登记、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内进入评审；是否通过，需以验收对照和测试断言为准。该结论不包含 Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、存储后端替换、全并发安全或分布式可调度超时。

## 1. 上次要求补的 6 项证据

1. **push 状态**
   - `d8dc641` 已 push 到 `origin/master`
   - `mvp-0.3.6-parallel-runtime` 已 push，指向 `d8dc641`
   - 当前实现提交 `a658e67` 已 push
   - 当前 `HEAD` / `origin/master`：`a658e6725682782e424c7b8e8bbed6cd9d101d78`
2. **验收标准提交**
   - `docs/timeout-acceptance.md` 首次提交：`a658e67` `feat: persist schedulable timeouts per workflow and state`
3. **工作区**
   - 补本评审材料前：`master` 与 `origin/master` 一致，工作区干净
4. **`timeouts.sqlite` 未入库**
   - `.gitignore` 含 `*.sqlite`、`logs/**`
   - `git ls-files "*.sqlite"` 无结果
   - `git ls-files "logs/*"` 仅有 `logs/.gitkeep`
5. **下一项开工授权**
   - 请求文件：`docs/deepseek-parallel-runner-next-item-request.md`，提交 `d8dc641`
   - 你已判定：并行调度之后只批准可调度超时，不并列开工
6. **通过范围与不能写成的边界**
   - 见上文建议口径
   - 不能写成：可调度超时已完成、全并发超时安全、存储替换后超时也完成、分布式可调度超时已完成

## 2. 评审核对项

| 核对项 | 实际证据 |
|---|---|
| 表结构 | `workflow_id`、`state`、`started_at`、`heartbeat_at`；主键 `(workflow_id, state)`。没有 `attempt` 字段 |
| 重启恢复 tick | `test_restart_recovers_and_ticks_expired_registration` |
| 重试 1 次后升级并写审计 | `test_agent_timeout_retries_then_escalates`：`agent_timeout`、`retry_count`、`escalate` |
| `workflow_id` 不可复用标记 | `artifacts/{workflow_id}/` 目录存在即拒绝复用；`claim_workflow()` 独占创建 |
| 同 state 不互相清除 | `test_same_state_timeouts_do_not_clear_each_other` |
| 未做项禁止外推 | Web/IM、Redis/S3、同一 workflow 内并行、删除 `main`、存储替换均未做 |

已知限制：超时登记不保存 `attempt`。重试次数只在审计事件里。

## 3. 测试

```bash
pytest tests/ -v -rs
```

```text
88 passed, 1 skipped, 1 warning
SKIPPED [1] tests\test_llm_gateway_contract.py:197: set MAS_RUN_INTEGRATION=1 to run real LLM integration tests
```

新增核对测试：

- `tests/test_schedulable_timeout.py::test_timeout_schema_records_state_and_heartbeat_fields`
- `tests/test_schedulable_timeout.py::test_same_state_timeouts_do_not_clear_each_other`

## 4. 回滚

- 失败回退到 `mvp-0.3.6-parallel-runtime` / `d8dc641`
- 旧 tag 不移动
- 不打新的 `real-hardening` tag
- 本地 sqlite 不入库

## 5. 请判断

1. 上述 6 项证据是否足以正式开评审？
2. 可调度超时是否可以按限定范围通过评审？
3. 是否继续禁止 Web/IM、Redis/S3、同一 workflow 内并行和删除 `main`？
