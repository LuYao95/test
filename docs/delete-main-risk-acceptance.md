# 删除 `main`：保护规则风险接受记录

日期：2026-12-29  
范围：只读记录人类对“在未获取完整保护规则详情的情况下删除远程 `main`”的书面风险接受。本记录本身不删除 `main`，不改运行时，不改审查标准，不执行生产发布。

记录绑定提交：`912dbb34dba4f3aa2f0aba33cf0c61c96d618b65`  
实施验收标准：`docs/delete-main-acceptance.md` / `912dbb3`  
开工基线：`mvp-0.3.35-delete-main-authorization-close` / `62adf7b`

决定人：当前用户  
决定时间：2026-12-29  
决定方式：人类明确选择方案 B。本次决定不由实现侧代填，也不由 `--auto-human` / `ScriptedHumanGateway` 代填。  
DeepSeek 方案 B 文本只作为参考。本次记录以人类选择“落地方案B”为准。

## 记录时只读事实

| 项 | 结果 |
|---|---|
| 分支保护详情接口 | 返回 401 |
| 公开 API：`main.protected` | `false` |
| 公开 API：`master.protected` | `false` |
| GitHub 默认分支 | `master` |
| 仓库 workflow | 仅 `.github/workflows/controlled-real-llm-integration.yml` |
| workflow 是否监听 `main` | 否；仅 `workflow_dispatch` 和 schedule |
| `origin/main` | `cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2` |
| `origin/master` | `912dbb34dba4f3aa2f0aba33cf0c61c96d618b65` |
| `main` 与 `master` | 已分叉；`git rev-list --left-right --count origin/main...origin/master` 为 `1 110` |

这些事实不能写成已核对完整保护规则。

## 人工风险接受

> 我已知：分支保护详情接口返回 401；公开 API 仅显示 `main.protected=false`、`master.protected=false`；仓库仅有 workflow `controlled-real-llm-integration.yml`，不监听 `main`；`main` 与 `master` 已分叉，`main` 当前 commit 为 `cb447e9`；将在未获取完整保护规则详情的情况下删除远程 `main`。
>
> 我决定：接受该风险，授权执行删除远程 `main`；保留 `master` 为默认分支；不 force push、不重写历史；如需恢复，用 `cb447e9` 重建 `main`。

该接受不等于已经删除 `main`，不等于已核对完整保护规则，不等于质量合格，也不等于已经执行生产发布。

## 当前实际状态

本记录落库后，实际状态仍未改变：

- `main`：仍保留，未删除
- 默认分支：仍为 `master`
- 默认运行：Mock
- 存储：仍为 SQLite / 本地 artifacts / `InMemoryBus`
- 生产发布：批准保留，但暂不执行
- Redis/S3、同一 `workflow_id` 内并行、生产级权限/监控：继续暂不实施

## 不能写成

- 已经删除 `main`
- 已核对完整保护规则
- 已经执行生产发布
- 质量合格
- 风险已消除
- 默认 CI 已覆盖真实闭环
- 核心 pass 路径已稳定 pass

## 后续边界

本记录落库后，才允许按已提交验收标准执行删除远程 `main`。删除仍须单独执行、单独验收、单独评审。不得把本风险接受记录直接当成已经删除。其他暂不实施项和生产发布执行仍不得随本项开工。
