# 真实 LLM 端到端集成测试与受控手动门禁：完成标准与回滚检查点

日期：2026-12-25  
范围：只做真实 LLM 端到端集成测试与受控手动门禁。  
限定：当前 SQLite/本地 artifacts/InMemoryBus 不替换；不同 `workflow_id` 可并行；同一 `workflow_id` 内仍串行。真实集成默认跳过，不默认进 CI。

不做：Redis/S3、同一 `workflow_id` 内并行、删除 `main`、改状态机/消息信封/Agent Schema、生产监控、生产级多租户权限平台、把真实集成默认纳入 CI。

开工前基线：`mvp-0.3.11-human-queue-close` / `3d97a48`  
功能回滚点：`mvp-0.3.10-human-queue` / `95ebd99`  
更早回滚点：`mvp-0.3.9-audit-reporting-close` / `81ec7d8` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 真实 LLM 端到端集成测试与受控手动门禁已在“显式开关、默认跳过、三 Agent 闭环、脱敏摘要、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和测试断言为准。该结论不包含默认 CI、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产监控或生产级权限平台。本项通过不自动批准下一项开工。

## 完成标准

1. 显式设置 `MAS_RUN_INTEGRATION=1` 后，能跑真实三 Agent 闭环。
2. 默认 `pytest` 仍跳过全部真实集成测试。
3. 至少覆盖：核心 pass 路径、澄清闭环、宽文档负向 fail/升级路径。
4. 记录脱敏摘要：`workflow_id`、最终状态、`verdict`、`human_decision`、`revision_attempt`、误 pass/漏检标记（如可判定）。
5. API Key、`raw_output`、完整 `llm_traces` 不入公开仓库。
6. 缺少真实 LLM 环境变量时清晰报错，不静默回退 Mock。
7. 不修改状态机、消息信封、Agent Schema。
8. 不替换 SQLite、本地 artifacts、`InMemoryBus`。
9. `--auto-human` 仍仅用于测试。真实集成继续手动，不默认进 CI。
10. 默认 `pytest tests/ -v` 通过；原有非集成用例不回归。
11. 文档写明运行方式、限制、不能外推范围。
12. 若实际跑了真实集成，结果需能绑定到实现提交 hash。

## 完成标准与测试对照

| 标准 | 证据 |
|---|---|
| 1–3. 显式开关下的三 Agent 闭环 | `tests/test_real_llm_integration.py` |
| 2. 默认跳过 | 默认 `pytest` 中 integration 用例 skipped |
| 4–5. 脱敏摘要、敏感内容不入库 | 摘要断言不含 API Key / `raw_output`；`.gitignore` 继续忽略 artifacts/logs |
| 6. 缺配置不回退 Mock | 既有 `test_missing_real_llm_env_raises_clear_error`、`test_cli_real_llm_missing_env_exits` |
| 7–8. 不改运行时边界 | 不改状态机、Schema、信封 |
| 9. 真实集成手动 | 默认跳过；README 写明手动命令 |
| 10. 默认 pytest 通过 | 见评审材料 |
| 11. 文档 | `docs/real-llm-integration.md` |

## 已知限制

1. 真实模型输出不稳定，闭环测试只断言终态、Schema 路径和脱敏摘要，不把单次模型结论写成质量合格。
2. 宽文档路径允许 fail 后修订或升级，不强制一次 pass。
3. 漏检没有独立金标准，摘要中默认不可判定。
4. 本项不是生产监控，也不把真实集成默认纳入 CI。
5. `--auto-human` / `ScriptedHumanGateway` 仅用于测试闭环中的人类门禁。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.11-human-queue-close` / `3d97a48`。
2. 功能回滚仍可退到 `mvp-0.3.10-human-queue` / `95ebd99`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces` 不入库。
6. 失败时停止扩展 Redis/S3、同一 workflow 内并行、默认真集成进 CI。
