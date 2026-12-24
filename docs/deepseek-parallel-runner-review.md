# 并行调度正式评审材料

日期：2026-12-24  
请根据以下证据判断：并行调度是否可以按限定范围通过评审。不要假设未写出的能力已经完成。当前不能写成“多进程并行调度已完成”或“所有并发场景已覆盖”。

建议口径：

> 并行调度已在“不同 `workflow_id` 并行、同一 `workflow_id` 串行、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以并发边界测试和评审核对为准。该结论不包含 Web/IM、Redis/S3、可调度超时、删除 `main`、同一 workflow 内并行或存储后端替换。

## 1. 上次评审后补齐的内容

上次你要求核对 9 项，不能只凭测试名称放行。现已补测试，对照表见 `docs/parallel-runner-acceptance.md`。

1. 真实多进程：并行结果断言两个不同 `pid`
2. artifacts / audit / bus / 幂等隔离：分目录、按 workflow 过滤、`bus_history.json`、sqlite 计数
3. 并行下同一 `message_id` 跨 workflow 接受
4. 同一 workflow 内串行：审计从 `INIT` 到 `COMPLETED`
5. SQLite 并发 mark，journal_mode 为 WAL
6. 审计并发写后 40 行均可解析
7. 同一 `workflow_id` 目录独占创建，两个进程只有一个成功
8. 并行失败时 sibling 成功保留，失败 ID 不能复用
9. 真实 LLM 集成仍默认 skipped；并行 runner 使用脚本化人类门禁，`--auto-human` 仍仅测试

## 2. 测试

```bash
pytest tests/ -v -rs
```

```text
81 passed, 1 skipped, 1 warning
SKIPPED [1] tests\test_llm_gateway_contract.py:197: set MAS_RUN_INTEGRATION=1 to run real LLM integration tests
```

`1 warning` 仍来自 `langgraph` 弃用警告。

## 3. 仍明确不做

- Web/IM
- Redis/S3 / 存储替换
- 可调度超时
- 删除 `main`
- 同一 `workflow_id` 内并行
- 把当前结果外推为全并发安全或存储替换已完成

## 4. 回滚

- 失败回退到 `mvp-0.3.5-d1-runtime` / `1bcbf26`
- 更早回滚点仍是 `mvp-0.3.4-real-hardening` / `a7bd9a8`
- 旧 tag 不移动
- 不打新的 `real-hardening` tag

## 5. 请判断

1. 上述 9 项核对是否足以支持并行调度按限定范围通过评审？
2. 若通过，结论是否必须保持限定口径，不得外推？
3. 通过前/通过后是否继续禁止 Web/IM、Redis/S3、可调度超时和删除 `main`？
