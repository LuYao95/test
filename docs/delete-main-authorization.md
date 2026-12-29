# 删除 `main` 实施授权记录

日期：2026-12-29  
范围：只读记录人类对“删除 `main`”实施项的逐项授权。不改运行时，不改审查标准，不新增真实 LLM 调用，不改 CI，不删除 `main`，不实施其他已解除项，不执行生产发布。

记录绑定提交：`1aecb71308b2703d1962626324a7fc7f1dadf844`  
开工基线：`mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`  
`1aecb71` 相对 `3c9a370` 只新增验收标准文档，运行时未变。

决定人：当前用户  
决定时间：2026-12-29  
决定方式：逐项明确选择。本次决定不由 `--auto-human` / `ScriptedHumanGateway` 代填。  
DeepSeek 参考填写稿只作为参考。本次记录以人类逐项确认结果为准。

## 人工授权

> 授权进入“删除 `main` 实施授权记录”。本项只记录，不删除 `main`。若后续另开实施项，仅删除远程 `main`，保留 `master` 为默认分支；不 force push，不重写历史。删除前必须先记录 `main` 当前 commit，并审计默认分支、保护规则、workflow 触发和外部引用。如需恢复，用删除前 commit 重建 `main`。其他已解除项继续暂不实施。生产发布批准保留，但暂不执行。

该授权不等于已经删除 `main`，不等于已经执行生产发布，不等于质量合格，也不等于风险已消除。

## 逐项决定

| 事项 | 决定 |
|---|---|
| 是否授权进入本授权记录项 | 是，只做只读授权记录，本项不删除 `main` |
| 后续实施范围 | 仅删除远程 `main`，保留 `master` 为默认分支；不 force push，不重写历史 |
| 删除前审计 | 必须先记录 `main` 当前 commit，并审计默认分支、保护规则、workflow 触发和外部引用 |
| 回滚方式 | 如需恢复，用删除前 commit 重建 `main` |
| 其他已解除项 | Redis/S3、同一 `workflow_id` 内并行、生产级权限/监控继续暂不实施 |
| 生产发布 | 批准保留，但暂不执行 |
| 责任人 | 当前用户 |
| 验收标准 | `docs/delete-main-authorization-acceptance.md`，提交 `1aecb71` |

本项只授权，不实施。真正删除须另开实施项，并先提交该实施项验收标准。

## 只读审计

以下只记录当前可见事实，不构成删除执行。

| 项 | 结果 |
|---|---|
| 远程 `main` | 仍存在 |
| `origin/main` | `cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2` |
| `main` 提交说明 | `Initial commit` |
| 远程 `master` | `1aecb71308b2703d1962626324a7fc7f1dadf844` |
| GitHub 默认分支 | `master` |
| 公开 branches API：`main.protected` | `false` |
| 公开 branches API：`master.protected` | `false` |
| 分支保护详情接口 | 未授权，返回 401；不能写成已核对完整保护规则 |
| 仓库 workflow | 仅 `.github/workflows/controlled-real-llm-integration.yml` |
| workflow 是否监听 `main` | 否；仅 `workflow_dispatch` 和 schedule |
| `main` 与 `master` 关系 | 已分叉；`git rev-list --left-right --count origin/main...origin/master` 为 `1 105` |
| 本地当前分支 | `master` |
| README 口径 | `main` 仍保留为历史分支，不要把它当作当前代码入口 |

外部引用：

- README 和多份治理文档仍提到 `main` 仍保留、不要删除或不要当作当前入口
- 当前仓库 workflow 未引用 `main`
- 未发现运行时代码把 `main` 当作默认分支

回滚预备：

- 删除前应保留的 `main` commit：`cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2`
- 如需恢复，重建 `main` 指向该 commit
- 重建 `main` 不会把 `master` 历史写回 `main`

## 暂不实施项确认

| 事项 | 决定 |
|---|---|
| 删除 `main` | 本项只授权记录，不实施 |
| Redis/S3 存储替换 | 暂不实施 |
| 同一 `workflow_id` 内并行 | 暂不实施 |
| 生产级多租户权限平台 | 暂不实施 |
| 生产监控平台 | 暂不实施 |

## 生产发布执行授权

| 事项 | 决定 |
|---|---|
| 是否允许执行生产发布 | 暂不执行 |

## 当前实际状态

本授权记录落库后，实际状态仍未改变：

- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`，或受控 workflow 显式触发
- 默认 CI：仍不跑真实集成
- `main`：仍保留，未删除
- 存储：仍为 SQLite / 本地 artifacts / `InMemoryBus`
- 生产发布：批准保留，但暂不执行

## 范围与基线

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.32-controlled-real-llm-ci` / `a576127`
- 本项开工基线：`mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`

## 回滚点

- 本项回滚：`mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`
- 功能回滚：`mvp-0.3.32-controlled-real-llm-ci` / `a576127`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 旧 tag 不移动
- 不 force push `main`
- 本项不删除 `main`

## 已知限制继续保留

- 授权删除不等于已经删除
- 批准生产发布不等于已经执行生产发布
- 风险接受不等于风险消失
- 漏检不可判定
- 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass
- 受控真实集成进 CI 仍只是一次手动运行成功
- `ScriptedHumanGateway` 仅测试用，且未用于本次人工授权
- 分支保护详情接口未授权，完整保护规则未核对

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
109 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 不能写成

- 已经删除 `main`
- 已经实施 Redis/S3、同一 workflow 内并行、生产级权限平台或生产监控平台
- 已经执行生产发布
- 质量合格
- 风险已消除
- 默认 CI 已覆盖真实闭环
- 真实 LLM 已稳定验证
- 核心 pass 路径已稳定 pass

## 后续实施边界

本项通过后，是否开工“删除 `main`”实施项，需另行判定。该实施项必须先提交验收标准，再删除，再单独评审。不得把本授权记录直接当成已经删除。生产发布执行也必须单独开项。
