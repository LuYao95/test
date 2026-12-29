# 删除 `main` 实施授权记录：完成标准与回滚检查点

日期：2026-12-29  
范围：只读记录人类对“删除 `main`”实施项的逐项授权。  
限定：不改运行时、不改审查标准、不新增外部依赖；当前 SQLite/本地 artifacts/InMemoryBus 不替换；本项不改 CI，不删除 `main`，不实施 Redis/S3、同一 `workflow_id` 内并行、生产级权限平台或生产监控平台，不执行生产发布。

不做：代替人类填写授权；直接删除远程或本地 `main`；force push；重写历史；改 GitHub 默认分支；直接实施 Redis/S3、同一 `workflow_id` 内并行、生产级权限平台或生产监控平台；执行生产发布；把授权记录写成已经删除 `main` 或已经实施；把风险接受写成质量合格；新增真实 LLM 补样；修改状态机、消息信封、Agent Schema、审查 prompt、审查标准。

开工前基线：`mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`  
功能回滚点：`mvp-0.3.32-controlled-real-llm-ci` / `a576127`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
更早回滚点：`mvp-0.3.31-implementation-order-production-release-authorization-close` / `aefa1a8` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 删除 `main` 实施授权记录已在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和人工授权记录为准。该结论不包含功能改造、CI 改造、质量合格结论、生产发布执行、Redis/S3、同一 `workflow_id` 内并行或已经删除 `main`。本项通过不自动批准下一项开工。即使授权了删除 `main`，也不等于已经删除。

## 完成标准

1. 记录人类是否授权进入“删除 `main`”实施授权记录。不得由实现侧代填。
2. 记录删除范围：是否仅删除远程 `main`、是否保留 `master` 为默认分支、是否禁止 force push 和重写历史。不得由实现侧代填。
3. 记录删除前必须完成的只读审计项：`main` 当前 commit、默认分支、保护规则、workflow 触发、外部引用。不得由实现侧代填授权结论。
4. 记录回滚方式：如需恢复，用删除前 commit 重建 `main`。不得由实现侧代填。
5. 记录责任人、验收标准路径，以及其他已解除项是否继续暂不实施。不得由实现侧代填。
6. 记录是否允许执行生产发布。不得由实现侧代填。
7. 若人类未给出逐项授权，本项不得收口。
8. 即使记录了授权，本项也不删除 `main`，也不执行生产发布。真正删除须另开实施项，并先提交该实施项验收标准。
9. 必须原样记录人类逐项决定，不得改写成 DeepSeek 建议稿。
10. 不能写成质量合格、风险已消除、已经删除 `main`、已经实施或已经执行生产发布。
11. 不改运行时代码，不改 CI，不新增真实 LLM 调用。
12. 默认 `pytest` 仍为 `109 passed, 5 skipped` 不回归。
13. 记录文档不含 API Key、`raw_output`、`llm_traces`。
14. 文档写明：本项只做授权记录，不是功能改造，也不自动删除 `main`。
15. 此后沟通稿不再入库。

## 已知限制

1. 授权删除 `main` 不等于已经删除 `main`。
2. 批准生产发布不等于已经执行生产发布。
3. 风险接受不等于风险消失。
4. `--auto-human` / `ScriptedHumanGateway` 不能代替本次人工授权。
5. 漏检没有独立金标准。
6. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
7. 受控真实集成进 CI 仍只是一次手动运行成功，不能写成默认 CI 已覆盖真实闭环或真实 LLM 已稳定验证。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`。
2. 功能回滚仍可退到 `mvp-0.3.32-controlled-real-llm-ci` / `a576127`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 本项失败时停止删除 `main`、停止实施任何其他被解除项、停止执行生产发布。
7. 人类未完成逐项授权前，不写授权记录，不打本项收口 tag。
