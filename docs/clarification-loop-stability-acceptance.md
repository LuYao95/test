# 真实 LLM 澄清闭环稳定性补样与失败诊断：完成标准与回滚检查点

日期：2026-12-28  
范围：只做歧义文档 `examples/sample_doc.md` 的真实 LLM 澄清闭环稳定性补样与失败诊断。受控手动，不改审查标准。  
限定：当前 SQLite/本地 artifacts/InMemoryBus 不替换；真实集成默认跳过，不默认进 CI。

不做：修改状态机、消息信封、Agent Schema、审查 prompt、审查标准；为了 pass 放宽校验或缩小文档范围；改写 `sample_doc.md`；Redis/S3；同一 `workflow_id` 内并行；删除 `main`；默认真实集成进 CI；生产监控；生产级权限平台。

开工前基线：`mvp-0.3.17-wide-doc-negative-sampling-close` / `cc80307`  
功能回滚点：`mvp-0.3.16-wide-doc-negative-sampling` / `d20deda`  
更早回滚点：`mvp-0.3.15-core-pass-stability-close` / `fea019d` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 真实 LLM 澄清闭环稳定性补样与失败诊断已在“显式手动、至少 3 次、脱敏记录、不改审查标准、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和样本记录为准。该结论不包含功能改造、默认 CI、质量合格结论、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。

## 完成标准

1. 显式 `MAS_RUN_INTEGRATION=1` 下，对 `examples/sample_doc.md` 至少完成 3 次真实 LLM 补样。
2. 每次记录脱敏摘要：`workflow_id`、`state`、`req_review_status`、是否进入澄清、`verdict`、`human_decision`、`revision_attempt`、首轮 fail 原因分类、误 pass/漏检标记。
3. 每次绑定 commit hash 和运行时间。
4. 每次核对是否出现 `blocked → 澄清 → 审查可见澄清结论`。若未进入澄清，单独记录并诊断。
5. 若出现 pass，只记录为样本，不写成稳定质量结论。
6. 若最终 fail、升级 `resolve`，或澄清后仍无法闭环，输出原因和诊断，明确是否接受为已知限制。
7. 不出现事实错误被审查放过；若出现，单独列为风险。
8. 默认 `pytest` 仍为 `103 passed, 5 skipped` 不回归。
9. 脱敏摘要不含 API Key、`raw_output`、`llm_traces`。
10. 不修改状态机、消息信封、Agent Schema、审查 prompt、审查标准。
11. 文档写明：本项只做澄清闭环补样与诊断，不是功能改造，不改变审查标准。单次 pass 不能写成质量合格或长期稳定。

## 已知限制

1. 真实模型输出不稳定，3 次样本不能外推为长期稳定。
2. 单次 pass 不能写成质量合格。
3. 漏检没有独立金标准。
4. `--auto-human` / `ScriptedHumanGateway` 仅用于测试。
5. 上次真实集成中澄清路径最终 `blocked → pass → approve`，只能作为既有样本，不能代替本次补样。
6. 历史真实运行中，歧义文档在自动澄清后仍可能连续 fail。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.17-wide-doc-negative-sampling-close` / `cc80307`。
2. 功能回滚仍可退到 `mvp-0.3.16-wide-doc-negative-sampling` / `d20deda`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 失败时停止扩展 Redis/S3、同一 workflow 内并行、默认真集成进 CI。
