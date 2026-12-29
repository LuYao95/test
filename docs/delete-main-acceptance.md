# 删除 `main`：完成标准与回滚检查点

日期：2026-12-29  
范围：按已收口授权，删除远程 `main`。仅删除远程 `main`；保留 `master` 为默认分支；不 force push，不重写历史。  
限定：不改状态机、消息信封、Agent Schema、审查 prompt、审查标准；当前 SQLite/本地 artifacts/InMemoryBus 不替换；不改 CI；不实施 Redis/S3、同一 `workflow_id` 内并行、生产级权限平台或生产监控平台；不执行生产发布。

不做：删除 `master`；改 GitHub 默认分支；force push；重写历史；在保护规则未确认且未书面接受风险前删除 `main`；把授权记录写成已经删除；把删除 `main` 写成质量合格、风险已消除或生产发布执行；新增真实 LLM 补样；修改审查标准。

开工前基线：`mvp-0.3.35-delete-main-authorization-close` / `62adf7b`  
功能回滚点：`mvp-0.3.34-delete-main-authorization` / `0727928`  
授权记录：`docs/delete-main-authorization.md` / `b5f9140`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
删除前 `origin/main` 预备记录：`cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`  
不打新的 `real-hardening` tag。

评审结论口径：

> 删除 `main` 已在“仅删除远程 `main`、保留 `master` 为默认分支、不 force push、不重写历史、不改运行时/Schema/审查标准”的限定范围内进入评审；是否通过，需以验收对照和删除证据为准。该结论不包含质量合格结论、生产发布执行、Redis/S3、同一 `workflow_id` 内并行或生产级权限/监控。本项通过不自动批准下一项开工。授权删除不等于已经删除；本验收标准提交时 `main` 仍未删除。

## 完成标准

1. 本验收标准先提交，再执行删除。
2. 删除前重新记录 `origin/main` 当前 commit；当前预备值为 `cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`。
3. 删除前确认 GitHub 默认分支仍为 `master`。
4. 删除前确认保护规则不阻止删除；若分支保护详情接口仍返回 401，须由有权限人员书面确认，或书面接受风险并记录。未确认且未书面接受风险前，不得删除。
5. 删除前确认当前仓库 workflow 不监听 `main`，且无外部引用阻断删除。
6. 删除命令仅为 `git push origin --delete main`。
7. 不 force push，不重写历史，不删除 `master`，不改默认分支。
8. 删除后 `git ls-remote --heads origin main` 无输出。
9. 删除后 GitHub 默认分支仍为 `master`。
10. 默认 `pytest` 仍为 `109 passed, 5 skipped` 不回归。
11. README 写明 `main` 已删除，并记录回滚 commit。
12. 回滚方式：如需恢复，用删除前 commit 重建 `main`。
13. 文档写明：本项不是质量合格结论，不是生产发布执行，也不是生产监控。
14. 记录文档不含 API Key、`raw_output`、`llm_traces`。
15. 此后沟通稿不再入库。

## 已知限制

1. 授权删除不等于已经删除。
2. 分支保护详情接口此前返回 401，不能写成已核对完整保护规则。
3. 公开 branches API 显示 `protected=false`，不等于完整保护规则已核对。
4. `main` 与 `master` 已分叉；重建 `main` 只恢复历史分支，不会把 `master` 历史写回 `main`。
5. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
6. 受控真实集成进 CI 仍只是一次手动运行成功，不能写成默认 CI 已覆盖真实闭环或真实 LLM 已稳定验证。
7. `--auto-human` / `ScriptedHumanGateway` 仅测试用。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.35-delete-main-authorization-close` / `62adf7b`。
2. 功能回滚仍可退到 `mvp-0.3.34-delete-main-authorization` / `0727928`。
3. 若已删除 `main` 且需恢复，用删除前 commit 重建远程 `main`。
4. 旧 tag 不移动。
5. 不 force push `master`，不删除 `master`。
6. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
7. 失败时停止删除、停止实施任何其他被解除项、停止执行生产发布。
8. 保护规则未确认且未书面接受风险前，不删除 `main`。
