# D0 三件事执行证据

日期：2026-12-24  
本文件只记录已执行结果，不新增确认口径。阶段 D 实施仍禁止。

## 1. docs-only 提交与 push

- 状态表提交：`f7a92d7` `docs: record D0 precondition status table`
- 证据提交：`8fbdc10` `docs: align D0 evidence hashes with pushed master`
- 已 push：`a71fab5..8fbdc10  master -> master`
- 本地 `HEAD` 与 `origin/master` 均为 `8fbdc1056259a565e49e455d096ecf2ca2b843f0`
- 未打新的 `real-hardening` tag
- 运行时基线仍为 `a7bd9a8` / `mvp-0.3.4-real-hardening`
- `a7bd9a8..HEAD` 仅含文档与 README，无运行时代码

## 2. D0 前置项状态表

已写入 `docs/d0-formal-review-conclusion.md`。

| 前置项 | 状态 |
|---|---|
| 多 workflow 隔离 | 已关闭（设计确认，未实施） |
| 幂等键 | 已关闭（设计确认，未实施） |
| Web/IM | 已关闭（设计确认，未实施） |
| 存储替换 | 已关闭（设计确认，未实施） |
| 可调度超时 | 已关闭（设计确认，未实施） |
| 回滚权限 | 已关闭（设计确认，未实施） |
| 迁移 | 已关闭（设计确认，未实施） |
| 真实集成手动 | 已关闭 |
| `--auto-human` 测试专用 | 已关闭 |
| trace/`raw_output` 不入库 | 已关闭 |
| 默认分支 | 未关闭 |
| 宽文档正常 fail 样本 | 已关闭 |

## 3. 默认分支

- GitHub API：`default_branch` 仍为 `main`
- `origin/main` = `cb447e9`
- `origin/master` = `8fbdc10`
- 当前环境无 `gh`，`GITHUB_TOKEN` / `GH_TOKEN` 未设置，无法切换默认分支
- 未 force push `main`
- 责任人：仓库所有者（需 GitHub 仓库设置权限）
- 时限：阶段 D 实施前
- README 已说明：默认分支切换完成前，请显式查看 `master` 或 `mvp-0.3.4-real-hardening`

## 4. 结论

默认分支是当前唯一未关闭的仓库设置项。阶段 D 实施仍禁止。
