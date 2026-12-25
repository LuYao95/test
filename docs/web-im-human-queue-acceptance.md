# 人类门禁 Web/IM 队列适配层：完成标准与回滚检查点

日期：2026-12-25  
范围：只做人类门禁的 Web/IM 队列适配层。  
限定：当前 SQLite/本地 artifacts/InMemoryBus 不替换；不同 `workflow_id` 可并行；同一 `workflow_id` 内仍串行。

不做：Redis/S3、同一 `workflow_id` 内并行、删除 `main`、改状态机/消息信封/Agent Schema、生产级多租户权限平台、生产监控平台。

开工前基线：`mvp-0.3.9-audit-reporting-close` / `81ec7d8`  
功能回滚点：`mvp-0.3.8-audit-reporting` / `78a9938`  
更早回滚点：`mvp-0.3.7-timeout-baseline` / `888d158`，`mvp-0.3.6-parallel-runtime` / `d8dc641` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 人类门禁 Web/IM 队列适配层已在“待办查询、决策提交、通知提醒、最小鉴权、幂等、审计、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不同 `workflow_id` 并行、同一 `workflow_id` 串行”的限定范围内进入评审；是否通过，需以验收对照和测试断言为准。该结论不包含 Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产级权限平台或生产监控。本项通过不自动批准下一项开工。

## 完成标准

1. 能列出待人类处理的 `WAITING_CLARIFICATION` / `AWAITING_FINAL_ACCEPTANCE` / `ESCALATED` 待办。
2. 能提交人类决策；决策符合现有 HumanDecision Schema；编排器能恢复。
3. 重复 `decision_id` 幂等，不重复推进状态。
4. 查询和提交接口都有最小鉴权；密钥不入库、不进日志。
5. 待办查询和决策提交写审计。
6. 查询待办为只读，不改工件。
7. Webhook/IM 通知只提醒，不承载状态机逻辑；通知失败不阻断编排。
8. 不修改状态机转换、消息信封、Agent Schema。
9. 不替换 SQLite、本地 artifacts、`InMemoryBus`。
10. `--auto-human` 仍仅用于测试。真实集成测试继续手动，不默认进 CI。
11. `pytest tests/ -v` 通过，现有 `97 passed, 1 skipped` 不回归，并新增适配层测试。
12. 文档写明：本项只是人类门禁适配层，不是生产级权限/多租户平台，不包含存储替换。

## 完成标准与测试对照

| 标准 | 证据 |
|---|---|
| 1. 待办列表 | `tests/test_human_queue.py` |
| 2. 决策提交并恢复编排器 | 同上，Mock 工作流从澄清/验收到 `COMPLETED` |
| 3. 重复 decision_id 幂等 | 同一决策提交两次，状态只推进一次 |
| 4. 最小鉴权 | 查询和提交在无 token / 错 token 时拒绝；响应和审计不含密钥 |
| 5. 审计 | 待办查询、决策提交、鉴权失败有审计事件 |
| 6. 查询只读 | 查询前后工件哈希不变 |
| 7. 通知失败不阻断 | Webhook 失败时工作流仍可提交决策 |
| 8–9. 不改运行时边界 | 不改状态机、Schema、信封；仍用本地存储 |
| 10. 真实集成默认跳过 | 既有 `test_real_llm_integration_skipped_without_key` |
| 11. pytest 通过 | 见评审材料 |
| 12. 口径与限制文档 | `docs/web-im-human-queue.md` |

## 已知限制

1. 编排器恢复依赖仍在等待的 runner 进程；本项不是分布式人类队列。
2. IM 只推送待办摘要和回写链接，不在聊天里直接改工件。
3. CLI 与 `--auto-human` 继续保留；`--auto-human` 仅用于测试。
4. 本项不是生产级多租户权限平台。
5. HTTP 默认仅本地/受信网络；公网部署需反向代理、TLS 和限流。
6. 查询和提交均需 token；token 不入库、不进日志、不进响应。
7. 幂等仅本地提交文件，不是分布式幂等。
8. 当前不是完整 IM 机器人，只是本地 HTTP + CLI + 可选 Webhook 提醒。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.9-audit-reporting-close` / `81ec7d8`。
2. 功能回滚仍可退到 `mvp-0.3.8-audit-reporting` / `78a9938`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. 本地 sqlite、审计日志、artifacts、人类队列文件不入库。
6. 失败时停止扩展 Redis/S3、同一 workflow 内并行。
