# 真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断：完成标准与回滚检查点

日期：2026-12-28  
范围：只做宽文档 `examples/sample_doc_wide.md` 的真实 LLM 负向路径稳定性补样与误 pass 风险诊断。受控手动，不改审查标准。  
限定：当前 SQLite/本地 artifacts/InMemoryBus 不替换；真实集成默认跳过，不默认进 CI。

不做：修改状态机、消息信封、Agent Schema、审查 prompt、审查标准；为让宽文档 fail 或 pass 而放宽或收紧校验；缩小或扩大 `sample_doc_wide.md` 范围；Redis/S3；同一 `workflow_id` 内并行；删除 `main`；默认真实集成进 CI；生产监控；生产级权限平台。

开工前基线：`mvp-0.3.15-core-pass-stability-close` / `fea019d`  
功能回滚点：`mvp-0.3.14-core-pass-stability` / `9d2c475`  
更早回滚点：`mvp-0.3.13-real-llm-integration-close` / `ab75393` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断已在“显式手动、至少 3 次、脱敏记录、不改审查标准、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和样本记录为准。该结论不包含功能改造、默认 CI、质量合格结论、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。

## 完成标准

1. 显式 `MAS_RUN_INTEGRATION=1` 下，对 `examples/sample_doc_wide.md` 至少完成 3 次真实 LLM 补样。
2. 每次记录脱敏摘要：`workflow_id`、`state`、`req_review_status`、`verdict`、`human_decision`、`revision_attempt`、首轮 fail 原因分类、误 pass/漏检标记。
3. 每次绑定 commit hash 和运行时间。
4. 若出现 `verdict=pass` 且最终 `human_decision=approve`，立即列为 P0 风险并停止补样，不得收口。
5. 若为 `fail → resolve` 或 `fail → revise`，记录首轮 fail 原因和诊断。
6. 不出现事实错误被审查放过；若出现，单独列为风险。
7. 默认 `pytest` 仍为 `103 passed, 5 skipped` 不回归。
8. 脱敏摘要不含 API Key、`raw_output`、`llm_traces`。
9. 不修改状态机、消息信封、Agent Schema、审查 prompt、审查标准。
10. 文档写明：本项只做负向路径补样与误 pass 诊断，不是功能改造，不改变审查标准。单次 fail 不能写成质量合格或长期稳定。

## 已知限制

1. 真实模型输出不稳定，3 次样本不能外推为长期稳定。
2. 单次 fail 不能写成质量合格。
3. 漏检没有独立金标准。
4. `--auto-human` / `ScriptedHumanGateway` 仅用于测试。
5. 上次真实集成中宽文档最终 `fail → resolve`，只能作为既有样本，不能代替本次补样。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.15-core-pass-stability-close` / `fea019d`。
2. 功能回滚仍可退到 `mvp-0.3.14-core-pass-stability` / `9d2c475`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 失败时停止扩展 Redis/S3、同一 workflow 内并行、默认真集成进 CI。
7. 若出现误 pass，停止补样，不打本项收口 tag。
