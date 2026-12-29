# 删除 `main` 正式评审结论

结论：删除 `main` 本项完全收口。限定范围内有条件通过评审。README 已补记，文档与基线一致。远程 `main` 已删除，默认分支仍为 `master`。

> 删除 `main`，本项完全收口：在“仅删除远程 `main`、保留 `master` 为默认分支、不 force push、不重写历史、不改运行时/Schema/审查标准”的限定范围内有条件通过评审。该结论不包含质量合格结论、生产发布执行、Redis/S3、同一 `workflow_id` 内并行或生产级权限/监控。本项通过不自动批准下一项开工。已核对完整保护规则不能成立；本项依据人类书面风险接受执行删除。完全收口只指治理记录和文档收口，不表示质量合格或已经执行生产发布。

条件：

1. 实施验收标准先提交：`912dbb3`
2. 人类书面风险接受后提交：`ef11387`
3. 删除前 `origin/main`：`cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`
4. 删除命令：`git push origin --delete main`，结果成功
5. 删除后 `git ls-remote --heads origin main` 无输出；GitHub branches API 对 `main` 返回 404；远程仅剩 `master`
6. GitHub 默认分支仍为 `master`
7. 默认测试：`109 passed, 5 skipped, 1 warning`
8. 结论首次落库前 `HEAD` / `origin/master` 均为 `159d25d`，写沟通稿前工作区干净；沟通稿按约定不入库
9. 结论首次落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.36-delete-main`，指向 `435bb39`，旧 tag 不移动
10. 开工前基线 tag `mvp-0.3.35-delete-main-authorization-close` / `62adf7b` 是上一项收口基线，不是本项结论 tag
11. 发布候选基线仍为 `mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
12. README 基线补记：`12ad40c`，docs-only，运行时未变；README 已写当前阶段基线 `mvp-0.3.36-delete-main` / `435bb39`
13. 结论首次落库时曾写“README 基线记录滞后”，该表述只记录补记前历史状态；README 补记后已改为“README 已补记，文档与基线一致”
14. 分支保护详情接口返回 401；不能写成已核对完整保护规则
15. `1e5bee4` 仍为一次性历史沟通稿存档例外；此后沟通稿不再入库

本结论依据已提交验收标准、人类风险接受和删除验收证据落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/delete-main-acceptance.md`，提交 `912dbb3`
- 人工授权记录：`docs/delete-main-authorization.md`，提交 `b5f9140`
- 风险接受记录：`docs/delete-main-risk-acceptance.md`，提交 `ef11387`
- 默认测试：`109 passed, 5 skipped, 1 warning`
- 回滚点：`mvp-0.3.35-delete-main-authorization-close` / `62adf7b`
- 功能回滚点：`mvp-0.3.34-delete-main-authorization` / `0727928`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 阶段基线 tag：`mvp-0.3.36-delete-main` / `435bb39`
- README 补记提交：`12ad40c`，docs-only，运行时未变
- 删除前回滚 commit：`cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 本项未改运行时代码，未改 CI，未改默认分支，未替换存储，未执行生产发布
- 本项未 force push，未重写历史，未删除 `master`

## 实施口径

- 决定人：当前用户
- 风险接受方式：方案 B，书面接受未获取完整保护规则详情的风险
- 非 `--auto-human` / `ScriptedHumanGateway` 代填
- 删除范围：仅删除远程 `main`
- 保留 `master` 为默认分支
- 不 force push，不重写历史

删除前复核：

- `origin/main` 仍为 `cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`
- GitHub 默认分支为 `master`
- 风险接受记录已落库：`ef11387`

删除结果：

- `git push origin --delete main` 成功
- 远程 `main` 已删除
- 远程仅剩 `master`
- GitHub 默认分支仍为 `master`
- README 已写明远程 `main` 已删除，回滚 commit 为 `cb447e9`，提交 `159d25d`

当前实际状态：

- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`，或受控 workflow 显式触发
- 默认 CI：仍不跑真实集成
- 远程 `main`：已删除
- 默认分支：`master`
- 存储：仍为 SQLite / 本地 artifacts / `InMemoryBus`
- 生产发布：批准保留，但暂不执行
- Redis/S3、同一 `workflow_id` 内并行、生产级权限/监控：继续暂不实施

如需恢复：用 `cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2` 重建远程 `main`。重建 `main` 不会把 `master` 历史写回 `main`。

## 通过范围只覆盖

- 仅删除远程 `main`
- 保留 `master` 为默认分支
- 不 force push
- 不重写历史
- 不改运行时
- 不改审查标准
- 不改 CI
- 不替换存储
- 不执行生产发布

## 已知限制

1. 分支保护详情接口返回 401，不能写成已核对完整保护规则。
2. 本项依据人类书面风险接受执行删除。
3. 授权删除不等于已经删除；本结论记录的是实际删除并验收后的状态。
4. 批准生产发布不等于已经执行生产发布。
5. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
6. 受控真实集成进 CI 仍只是一次手动运行成功。
7. `--auto-human` / `ScriptedHumanGateway` 仅测试用。

## 不能写成

- 已核对完整保护规则
- 已经实施 Redis/S3、同一 workflow 内并行、生产级权限平台或生产监控平台
- 已经执行生产发布
- 质量合格
- 风险已消除
- 默认 CI 已覆盖真实闭环
- 真实 LLM 已稳定验证
- 核心 pass 路径已稳定 pass

## 后续边界

本项通过后是否进入下一项，需另行判定。其他已解除项继续暂不实施。生产发布仍暂不执行。

本项完全收口后，仍不得把删除 `main` 写成质量合格或已经执行生产发布。未另开下一项授权前，不得实施 Redis/S3、同一 `workflow_id` 内并行、生产级权限平台或生产监控平台，不得执行生产发布。
