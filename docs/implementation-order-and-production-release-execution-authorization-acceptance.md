# 实施顺序与生产发布执行授权记录：完成标准与回滚检查点

日期：2026-12-28  
范围：只读记录人类对实施顺序、首个实施项范围、暂不实施项，以及是否执行生产发布的逐项授权。  
限定：不改运行时、不改审查标准、不新增外部依赖；当前 SQLite/本地 artifacts/InMemoryBus 不替换；本项不改 CI，不删除 `main`，不实施任何被解除项，不执行生产发布。

不做：代替人类填写授权；直接实施受控真实集成进 CI、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产级权限平台或生产监控平台；执行生产发布；把授权记录写成已经实施或已经发布；把风险接受写成质量合格；新增真实 LLM 补样；修改状态机、消息信封、Agent Schema、审查 prompt、审查标准。

开工前基线：`mvp-0.3.29-second-prohibition-lift-production-release-decision-close` / `194430f`  
功能回滚点：`mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
更早回滚点：`mvp-0.3.27-prohibition-lift-production-release-decision-close` / `7859580` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 实施顺序与生产发布执行授权记录已在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和人工授权记录为准。该结论不包含功能改造、CI 改造、质量合格结论、生产发布执行、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。即使授权了某一实施项，也不等于已经实施。

## 完成标准

1. 记录人类决定先实施哪一项。不得由实现侧代填。
2. 记录首个实施项的范围、明确不做、验收标准路径、回滚点、责任人。不得由实现侧代填。
3. 记录其他已解除项是否暂不实施。不得由实现侧代填。
4. 记录是否允许执行生产发布。不得由实现侧代填。
5. 若人类未给出逐项授权，本项不得收口。
6. 即使记录了授权，本项也不实施被授权项，也不执行生产发布。
7. 必须原样记录人类逐项决定，不得改写成 DeepSeek 建议稿。
8. 不能写成质量合格、风险已消除、已经实施或已经执行生产发布。
9. 不改运行时代码，不改 CI，不新增真实 LLM 调用。
10. 默认 `pytest` 仍为 `103 passed, 5 skipped` 不回归。
11. 记录文档不含 API Key、`raw_output`、`llm_traces`。
12. 文档写明：本项只做授权记录，不是功能改造，也不自动实施任何被授权项。
13. 此后沟通稿不再入库。

## 已知限制

1. 授权实施不等于已经实施。
2. 批准生产发布不等于已经执行生产发布。
3. 风险接受不等于风险消失。
4. `--auto-human` / `ScriptedHumanGateway` 不能代替本次人工授权。
5. 漏检没有独立金标准。
6. R1–R9 仍是已知限制。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.29-second-prohibition-lift-production-release-decision-close` / `194430f`。
2. 功能回滚仍可退到 `mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 本项失败时停止改 CI、停止实施任何被解除项、停止执行生产发布。
7. 人类未完成逐项授权前，不写授权记录，不打本项收口 tag。
