# 删除 `main` 实施授权记录正式评审结论

结论：删除 `main` 实施授权记录本项完全收口。限定范围内有条件通过评审。README 已补记，文档与基线一致。`main` 仍保留，未删除。

> 删除 `main` 实施授权记录，本项完全收口：在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换、不删除 `main`、不改默认分支、不改保护规则”的限定范围内有条件通过评审。该结论不包含实施删除 `main`、功能改造、CI 改造、质量合格结论、生产发布执行、Redis/S3、同一 `workflow_id` 内并行或生产级权限/监控。本项通过不自动批准下一项开工。授权删除 `main` 不等于已经删除。完全收口只指治理记录和文档收口，不表示已经删除 `main`。

条件：

1. 验收标准先提交：`1aecb71`
2. 人工授权记录后提交：`b5f9140`
3. 结论首次落库前 `HEAD` / `origin/master` 均为 `b5f9140`，写沟通稿前工作区干净；沟通稿按约定不入库
4. 记录绑定 `1aecb71`；`3c9a370..1aecb71` 仅新增验收标准，运行时未变
5. 默认测试：`109 passed, 5 skipped, 1 warning`
6. 结论首次落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.34-delete-main-authorization`，指向 `0727928`，旧 tag 不移动
7. 开工前基线 tag `mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370` 是上一项收口基线，不是本项结论 tag
8. 发布候选基线仍为 `mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
9. README 基线补记：`a87533b`，docs-only，运行时未变；README 已写当前阶段基线 `mvp-0.3.34-delete-main-authorization` / `0727928`
10. 结论首次落库时曾写“README 基线记录滞后”，该表述只记录补记前历史状态；README 补记后已改为“README 已补记，文档与基线一致”
11. 分支保护详情接口返回 401；公开 branches API 只显示 `main.protected=false`、`master.protected=false`；不能写成已核对完整保护规则
12. 删除前须由有权限人员确认保护规则和外部引用，或书面接受风险并记录
13. `1e5bee4` 仍为一次性历史沟通稿存档例外；此后沟通稿不再入库

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/delete-main-authorization-acceptance.md`，提交 `1aecb71`
- 人工授权记录：`docs/delete-main-authorization.md`，提交 `b5f9140`
- 记录绑定提交：`1aecb71`
- 默认测试：`109 passed, 5 skipped, 1 warning`
- 回滚点：`mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`
- 功能回滚点：`mvp-0.3.32-controlled-real-llm-ci` / `a576127`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 阶段基线 tag：`mvp-0.3.34-delete-main-authorization` / `0727928`
- README 补记提交：`a87533b`，docs-only，运行时未变
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 本项未改运行时代码，未新增真实 LLM 调用
- 本项未改 CI，未删除 `main`，未改默认分支，未改保护规则，未替换存储，未执行生产发布

## 人工授权口径

- 决定人：当前用户
- 决定时间：2026-12-29
- 决定方式：逐项明确选择
- 非 `--auto-human` / `ScriptedHumanGateway` 代填
- 人工授权：授权进入删除 `main` 实施授权记录；本项只记录，不删除 `main`；若后续另开实施项，仅删除远程 `main`，保留 `master` 为默认分支；不 force push，不重写历史；删除前必须先记录 `main` 当前 commit，并审计默认分支、保护规则、workflow 触发和外部引用；如需恢复，用删除前 commit 重建 `main`；其他已解除项继续暂不实施；生产发布批准保留，但暂不执行

逐项决定：

| 事项 | 决定 |
|---|---|
| 是否授权进入本授权记录项 | 是，只做只读授权记录，本项不删除 `main` |
| 后续实施范围 | 仅删除远程 `main`，保留 `master` 为默认分支；不 force push，不重写历史 |
| 删除前审计 | 必须先记录 `main` 当前 commit，并审计默认分支、保护规则、workflow 触发和外部引用 |
| 回滚方式 | 如需恢复，用删除前 commit 重建 `main` |
| 其他已解除项 | Redis/S3、同一 `workflow_id` 内并行、生产级权限/监控继续暂不实施 |
| 生产发布 | 批准保留，但暂不执行 |
| 责任人 | 当前用户 |

只读审计：

- `origin/main` 仍为 `cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`，提交说明 `Initial commit`
- GitHub 默认分支为 `master`
- 公开 branches API：`main.protected=false`，`master.protected=false`
- 分支保护详情接口未授权，返回 401
- 仓库仅有 workflow：`controlled-real-llm-integration.yml`，不监听 `main`
- `main` 与 `master` 已分叉；`git rev-list --left-right --count origin/main...origin/master` 为 `1 105`
- 回滚预备 commit：`cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`

当前实际状态未变：

- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`，或受控 workflow 显式触发
- 默认 CI：仍不跑真实集成
- `main`：仍保留，未删除
- 存储：仍为 SQLite / 本地 artifacts / `InMemoryBus`
- 生产发布：批准保留，但暂不执行

范围与基线：

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.34-delete-main-authorization` / `0727928`
- 本项开工基线：`mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 本项回滚点：`mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`
- 功能回滚点：`mvp-0.3.32-controlled-real-llm-ci` / `a576127`

已知限制保留：

- 授权删除不等于已经删除
- 批准生产发布不等于已经执行生产发布
- 风险接受不等于风险消失
- 漏检不可判定
- 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass
- 受控真实集成进 CI 仍只是一次手动运行成功
- `ScriptedHumanGateway` 仅测试用，且未用于本次人工授权
- 分支保护详情接口未授权，完整保护规则未核对

## 通过范围只覆盖

- 只读记录删除 `main` 实施授权
- 删除范围、审计要求、回滚方式、暂不实施项
- 不改运行时
- 不改审查标准
- 不改 CI
- 不删除 `main`
- 不改默认分支
- 不改保护规则
- 不替换存储
- 不执行生产发布
- 当前 SQLite / 本地 artifacts / `InMemoryBus` 不替换

## 已知限制

1. 授权删除 `main` 不等于已经删除 `main`。
2. 批准生产发布不等于已经执行生产发布。
3. 风险接受不等于风险消失。
4. 真实模型输出不稳定。
5. 漏检默认不可判定。
6. 默认 CI 仍不跑真实集成。
7. `--auto-human` / `ScriptedHumanGateway` 仅测试用，且未用于本次人工授权。
8. 分支保护详情接口返回 401，不能写成已核对完整保护规则。
9. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。

## 不能写成

- 已经删除 `main`
- 已经实施 Redis/S3、同一 workflow 内并行、生产级权限平台或生产监控平台
- 已经执行生产发布
- 质量合格
- 风险已消除
- 真实 LLM 多路径已稳定验证
- 默认 CI 已覆盖真实闭环
- 核心 pass 路径已稳定 pass
- 已核对完整保护规则

## 后续边界

本项通过后是否进入下一项，需另行判定。若申请，下一项只能是“删除 `main`”实施项。该实施项必须先提交验收标准，再由有权限人员确认保护规则和外部引用，再删除远程 `main`，再单独评审。生产发布执行仍需另行单独授权，不能随该实施项执行。

本项完全收口后，仍不得把授权写成已经删除 `main`。未另开实施项前，不得删除 `main`，不得实施任何其他被解除项，不得执行生产发布。若申请下一项，只能是“删除 `main`”实施项；该实施项必须先提交验收标准，再由有权限人员确认保护规则和外部引用，或书面接受风险并记录。
