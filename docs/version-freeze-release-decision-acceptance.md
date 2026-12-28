# 版本冻结与发布决策记录：完成标准与回滚检查点

日期：2026-12-28  
范围：只读记录人类是否进入发布候选、发布范围、已知限制 R1–R9、回滚 tag 和仍禁止事项。  
限定：不改运行时、不改审查标准、不新增外部依赖；当前 SQLite/本地 artifacts/InMemoryBus 不替换；真实集成默认跳过，不默认进 CI。

不做：代替人类作出发布决策；把发布候选写成生产发布批准；把风险接受写成质量合格；新增真实 LLM 补样；修改状态机、消息信封、Agent Schema、审查 prompt、审查标准；Redis/S3；同一 `workflow_id` 内并行；删除 `main`；默认真实集成进 CI；生产监控；生产级权限平台。

开工前基线：`mvp-0.3.23-pre-release-human-risk-acceptance-close` / `81d62b9`  
功能回滚点：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
更早回滚点：`mvp-0.3.21-real-llm-stability-risk-list-close` / `6c46e6b` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 版本冻结与发布决策记录已在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和人工发布决策记录为准。该结论不包含功能改造、默认 CI、质量合格结论、生产发布批准、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。

## 完成标准

1. 记录人类是否进入发布候选。不得由实现侧代填。
2. 记录发布范围：当前仓库、当前基线、默认 Mock、显式真实 LLM、已知限制。
3. 记录已知限制 R1–R9，并写明人工已接受这些限制，但不批准生产发布。
4. 记录回滚 tag 和回滚点。
5. 记录仍禁止事项。
6. 若人类未给出是否进入发布候选的决定，本项不得收口。
7. 即使进入发布候选，也不能写成生产发布批准、质量合格或风险已消除。
8. 不改运行时代码，不新增真实 LLM 调用。
9. 默认 `pytest` 仍为 `103 passed, 5 skipped` 不回归。
10. 记录文档不含 API Key、`raw_output`、`llm_traces`。
11. 文档写明：本项只做版本冻结与发布决策记录，不是功能改造，不改变审查标准，也不是生产发布批准。

## 已知限制

1. 进入发布候选不等于生产发布批准。
2. 风险接受不等于风险消失。
3. `--auto-human` / `ScriptedHumanGateway` 不能代替本次人工发布决策。
4. 漏检没有独立金标准。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.23-pre-release-human-risk-acceptance-close` / `81d62b9`。
2. 功能回滚仍可退到 `mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 失败时停止扩展 Redis/S3、同一 workflow 内并行、默认真集成进 CI。
7. 人类未完成发布决策前，不写决策记录，不打本项收口 tag。
