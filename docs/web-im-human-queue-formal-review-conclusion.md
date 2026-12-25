# 人类门禁 Web/IM 队列适配层正式评审结论

结论：人类门禁 Web/IM 队列适配层本项收口完成。限定范围内有条件通过评审。

> 人类门禁 Web/IM 队列适配层已在“待办查询、决策提交、通知提醒、最小鉴权、幂等、审计、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内有条件通过评审。该结论不包含 Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产级权限平台、完整 IM 机器人或生产监控。本项通过不自动批准下一项开工。

条件：

1. 验收标准先提交：`93e0804`
2. 实现提交并 push：`59c2061`
3. 落库前 `HEAD` / `origin/master` 均为 `59c2061`，写沟通稿前工作区干净；沟通稿按约定不入库并已删除
4. 实现提交上重跑测试：`102 passed, 1 skipped, 1 warning`
5. 查询和提交均要求 token
6. 本结论落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.10-human-queue`，旧 tag 不移动

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/web-im-human-queue-acceptance.md`，提交 `93e0804`
- 实现提交：`59c2061` `feat: add authenticated human queue adapter for web/im gate`
- 测试：`102 passed, 1 skipped, 1 warning`
- 回滚点：`mvp-0.3.9-audit-reporting-close` / `81ec7d8`
- 功能回滚点：`mvp-0.3.8-audit-reporting` / `78a9938`
- 更早回滚点：`mvp-0.3.7-timeout-baseline` / `888d158`，`mvp-0.3.6-parallel-runtime` / `d8dc641`
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 实现未改 `orchestrator/state_machine.py`、`orchestrator/messages.py`、`orchestrator/timeout.py`、`schemas/`、`agents/`

## 通过范围只覆盖

- 文件队列人类门禁
- 待办查询覆盖 `WAITING_CLARIFICATION` / `AWAITING_FINAL_ACCEPTANCE` / `ESCALATED`
- 决策提交 `approve / reject / revise / resolve`
- 决策工件仍由现有状态机路径写入
- 重复 `decision_id` 本地幂等
- 查询和提交均要求 `MAS_HUMAN_TOKEN`
- 审计不含 token
- 可选 Webhook 只提醒，失败不阻断
- 当前 SQLite / 本地 artifacts / `InMemoryBus` 不替换
- 不同 `workflow_id` 并行、同一 `workflow_id` 串行

## 安全边界

- `MAS_HUMAN_TOKEN` 不入库、不进日志、不进响应
- HTTP 默认绑定本地/受信网络，不直接暴露公网
- 查询响应不返回 token、`llm_traces` 或 `raw_output`
- Webhook 只发最小摘要
- 审计记录鉴权失败、重复提交、通知失败，但不记录 token

## 已知限制

1. 编排器恢复依赖仍在等待的 runner 进程，不是分布式人类队列。
2. 幂等仅本地提交文件，不是跨存储后端分布式幂等。
3. 当前不是完整 IM 机器人。
4. 本项不是生产级多租户权限平台。
5. `--auto-human` 仍仅用于测试。

## 不能写成

- Web/IM 人类队列已完成
- 生产级权限平台已完成
- 完整 IM 机器人已完成
- 分布式人类队列已完成
- 生产监控已完成

## 继续禁止

- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为分布式人类队列、全并发安全或存储替换已完成

本项通过后是否进入下一项，需另行判定。
