# D1 正式评审结论

结论：D1 在限定范围内通过评审。

> D1 已在“同一 Runtime 连续运行、同一 workflow 内串行、跨 workflow 隔离、`workflow_id + message_id` 复合幂等键”的限定范围内实现，并通过 D1 评审。该结论不包含多进程并行调度、并行 runner、Web/IM、Redis/S3、可调度超时、删除 `main` 等能力。D1 通过不自动批准下一项开工。

本结论依据 DeepSeek 对 `docs/d1-review-packet.md` 的判定落库。实现侧不能直接与 DeepSeek 对话。

## 评审依据

- 完成标准与测试对照：`docs/d1-acceptance.md`
- 评审材料：`docs/d1-review-packet.md`
- 测试：`72 passed, 1 skipped, 1 warning`
- `1 skipped`：既有真实 LLM 集成测试，默认关闭，不是 D1 用例
- `1 warning`：`langgraph` 弃用警告，不构成 D1 阻断
- Mock 冒烟 `wf-d1-smoke`：`COMPLETED`
- 回滚基线：`a7bd9a8` / `mvp-0.3.4-real-hardening`
- 旧 tag 不移动；本次不打新的 `real-hardening` tag

## 已知限制

1. 完成标准对照以 `docs/d1-acceptance.md` 及本结论对应提交为准。
2. 迁移成功路径有测试：旧库进入 `legacy`，新 workflow 不被旧 `message_id` 阻塞，再次打开库保持该语义。
3. 迁移中途失败原先没有独立异常测试名。后续已补 `test_legacy_migration_rolls_back_when_copy_fails`，只覆盖复制后失败这一条路径，仍不写成“所有迁移异常都已覆盖”。
4. 当前回滚依赖删除本地 `logs/idempotency.sqlite` 后重建，只适用于尚未做存储替换的范围。该文件不入库。
5. 当前隔离是同一 Runtime 连续运行隔离，不是多进程并行调度。

## 继续禁止

- Web/IM
- Redis/S3
- 可调度超时
- 删除 `main`
- 把 D1 结果外推为多进程并行调度已完成

D1 通过后是否进入下一项，需另行判定。
