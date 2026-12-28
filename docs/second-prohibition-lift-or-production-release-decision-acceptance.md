# 第二次禁止项解除或生产发布人工决策记录：完成标准与回滚检查点

日期：2026-12-28  
范围：只读记录人类新的逐项决定：是否解除某一项禁止、是否批准生产发布、范围、回滚点和仍禁止事项。  
限定：不改运行时、不改审查标准、不新增外部依赖；当前 SQLite/本地 artifacts/InMemoryBus 不替换；本项不改 CI，不删除 `main`，不实施任何被解除项，不执行生产发布。

不做：代替人类作出解除禁止或生产发布决定；直接实施 Redis/S3、同一 `workflow_id` 内并行、删除 `main`、受控或默认真实集成进 CI、生产级权限平台或生产监控平台；把决策记录写成已经实施或已经生产发布；把风险接受写成质量合格；新增真实 LLM 补样；修改状态机、消息信封、Agent Schema、审查 prompt、审查标准。

开工前基线：`mvp-0.3.27-prohibition-lift-production-release-decision-close` / `7859580`  
功能回滚点：`mvp-0.3.26-prohibition-lift-production-release-decision` / `7b6bc3d`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
更早回滚点：`mvp-0.3.25-version-freeze-release-decision-close` / `c1c9f00` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 第二次禁止项解除或生产发布人工决策记录已在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和人工决定记录为准。该结论不包含功能改造、默认 CI 改造、质量合格结论、生产发布执行、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。即使记录了解除或生产发布批准，也不等于已经实施或已经发布。

## 完成标准

1. 记录人类是否解除某一项禁止。不得由实现侧代填。
2. 记录人类是否批准生产发布。不得由实现侧代填。
3. 记录决定范围、回滚点和仍禁止事项。
4. 若人类未给出决定，本项不得收口。
5. 即使记录了解除或生产发布批准，本项也不实施被解除的禁止项，也不执行生产发布。
6. 必须原样记录人类逐项决定，不得改写成 DeepSeek 建议稿。
7. 不能写成质量合格、风险已消除或稳定验证。
8. 不改运行时代码，不新增真实 LLM 调用。
9. 默认 `pytest` 仍为 `103 passed, 5 skipped` 不回归。
10. 记录文档不含 API Key、`raw_output`、`llm_traces`。
11. 文档写明：本项只做人工决策记录，不是功能改造，不改变审查标准，也不自动实施任何禁止项。
12. 此后沟通稿不再入库。

## 已知限制

1. 记录“批准生产发布”不等于已经执行生产发布，也不等于质量合格。
2. 记录“解除禁止”不等于禁止项已实施。
3. 风险接受不等于风险消失。
4. `--auto-human` / `ScriptedHumanGateway` 不能代替本次人工决定。
5. 漏检没有独立金标准。
6. R1–R9 仍是已知限制，除非另有新的人工风险决定。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.27-prohibition-lift-production-release-decision-close` / `7859580`。
2. 功能回滚仍可退到 `mvp-0.3.26-prohibition-lift-production-release-decision` / `7b6bc3d`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 本项失败时停止扩展 Redis/S3、同一 workflow 内并行、真实集成进 CI、生产级权限平台和生产监控平台。
7. 人类未完成决定前，不写决策记录，不打本项收口 tag。
