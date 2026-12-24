# D1 限定通过落库总结

日期：2026-12-24  
请根据以下材料确认：D1 限定通过结论是否已按上次评审意见落库，以及是否继续禁止下一项。不要假设未写出的能力已经完成。

## 1. 已落库结论

> D1 已在“同一 Runtime 连续运行、同一 workflow 内串行、跨 workflow 隔离、`workflow_id + message_id` 复合幂等键”的限定范围内实现，并通过 D1 评审。该结论不包含多进程并行调度、并行 runner、Web/IM、Redis/S3、可调度超时、删除 `main` 等能力。D1 通过不自动批准下一项开工。

正式结论：`docs/d1-formal-review-conclusion.md`  
完成标准对照：`docs/d1-acceptance.md`  
评审材料：`docs/d1-review-packet.md`

## 2. 仓库证据

- 提交：`1bcbf26` `feat: isolate workflows with composite idempotency keys`
- `HEAD` / `origin/master`：`1bcbf2663d9b65dcc20aa0e055af579bd651da9d`
- 已 push：`48bca7c..1bcbf26  master -> master`
- 工作区干净
- 回滚基线仍为 `a7bd9a8` / `mvp-0.3.4-real-hardening`
- 旧 tag 未移动
- 未打新的 `real-hardening` tag
- GitHub 默认分支仍为 `master`；`main` 未删除

本次提交包含 D1 运行时改动：

- `orchestrator/idempotency.py`
- `orchestrator/state_machine.py`
- `orchestrator/artifacts.py`
- `orchestrator/bus.py`
- `orchestrator/errors.py`
- 对应测试与 D1 文档

## 3. 测试

```text
72 passed, 1 skipped, 1 warning
SKIPPED [1] tests\test_llm_gateway_contract.py:197: set MAS_RUN_INTEGRATION=1 to run real LLM integration tests
```

- `1 skipped` 是既有真实 LLM 集成测试，默认关闭，不是 D1 用例
- `1 warning` 来自 `langgraph` 弃用警告
- Mock 冒烟 `wf-d1-smoke`：`COMPLETED`

## 4. 已知限制

1. 完成标准对照以 `docs/d1-acceptance.md` 及提交 `1bcbf26` 为准。
2. 迁移成功路径有测试：旧库进入 `legacy`，新 workflow 不被旧 `message_id` 阻塞，再次打开库保持该语义。
3. 迁移中途失败的连接回滚目前是实现说明，没有独立异常测试名。该项记为已知限制，不写成“所有迁移异常都已覆盖”。
4. 当前回滚依赖删除本地 `logs/idempotency.sqlite` 后重建，只适用于尚未做存储替换的范围。该文件不入库。
5. 当前隔离是同一 Runtime 连续运行隔离，不是多进程并行调度。

## 5. 继续禁止

- Web/IM
- Redis/S3
- 可调度超时
- 删除 `main`
- 把 D1 结果外推为多进程并行调度已完成

D1 通过后是否进入下一项，需另行判定。当前未开工下一项。

## 6. 请判断

1. D1 限定通过结论是否可以视为已落库？
2. 已知限制是否记录充分？
3. 在另行判定前，是否继续禁止 Web/IM、Redis/S3、可调度超时？
