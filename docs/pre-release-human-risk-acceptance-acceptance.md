# 发布前人工风险接受与验收记录：完成标准与回滚检查点

日期：2026-12-28  
范围：只读记录人类对 R1–R9 的接受或不接受决定，以及发布前已知限制和人工验收结论。  
限定：不改运行时、不改审查标准、不新增外部依赖；当前 SQLite/本地 artifacts/InMemoryBus 不替换；真实集成默认跳过，不默认进 CI。

不做：代替人类作出风险接受决定；把风险接受写成质量合格或生产发布批准；新增真实 LLM 补样；修改状态机、消息信封、Agent Schema、审查 prompt、审查标准；Redis/S3；同一 `workflow_id` 内并行；删除 `main`；默认真实集成进 CI；生产监控；生产级权限平台。

开工前基线：`mvp-0.3.21-real-llm-stability-risk-list-close` / `6c46e6b`  
功能回滚点：`mvp-0.3.20-real-llm-stability-risk-list` / `d5d5db2`  
更早回滚点：`mvp-0.3.19-clarification-loop-stability-close` / `f5c7a63` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 发布前人工风险接受与验收记录已在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和人工决定记录为准。该结论不包含功能改造、默认 CI、质量合格结论、生产发布批准、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。

## 完成标准

1. 以已提交风险清单 `docs/real-llm-stability-risk-list.md` 中的 R1–R9 为唯一风险来源。
2. 每条风险必须有人类明确决定：接受或不接受。不得由实现侧代填。
3. 记录决定人、决定时间和决定口径。若人类未给出决定，本项不得收口。
4. 记录发布前已知限制，并写明不能写成质量合格、稳定验证或生产发布批准。
5. 人工验收结论只能覆盖“是否接受当前已知限制”，不能外推为系统质量合格。
6. 若任一条风险被判定为不接受，记录为未关闭风险，不得写成全部接受。
7. 不改运行时代码，不新增真实 LLM 调用。
8. 默认 `pytest` 仍为 `103 passed, 5 skipped` 不回归。
9. 记录文档不含 API Key、`raw_output`、`llm_traces`。
10. 文档写明：本项只做人工风险接受与验收记录，不是功能改造，不改变审查标准，也不是生产发布批准。

## 已知限制

1. 风险接受不等于风险消失。
2. 人工验收记录不等于生产发布批准。
3. `--auto-human` / `ScriptedHumanGateway` 不能代替本次人工决定。
4. 漏检没有独立金标准。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.21-real-llm-stability-risk-list-close` / `6c46e6b`。
2. 功能回滚仍可退到 `mvp-0.3.20-real-llm-stability-risk-list` / `d5d5db2`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 失败时停止扩展 Redis/S3、同一 workflow 内并行、默认真集成进 CI。
7. 人类未完成 R1–R9 决定前，不写验收记录，不打本项收口 tag。
