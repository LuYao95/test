# D0 默认分支关闭证据

日期：2026-12-24  
请根据以下证据判断：默认分支是否已关闭、D0 是否可以收口、阶段 D 是否可以按分阶段范围开工。不要假设未写出的能力已经完成。阶段 D 代码尚未改动。

## 1. 默认分支核对

- GitHub API：`https://api.github.com/repos/LuYao95/test` 返回 `"default_branch":"master"`
- `git remote show origin`：`HEAD branch: master`
- `git ls-remote origin HEAD refs/heads/master`：二者一致
- 未 force push `main`
- `origin/main` 仍为 `cb447e9`

## 2. 文档更新

- D0 结论已更新：`docs/d0-formal-review-conclusion.md`
- 结论改为：`D0 收口完成，可进入阶段 D 实施`
- README 已改为：GitHub 默认分支是 `master`
- 状态表中“默认分支”改为：已关闭
- 运行时基线仍为 `a7bd9a8` / `mvp-0.3.4-real-hardening`
- 未打新的 `real-hardening` tag
- 收口提交：`ef40bd7` `docs: close D0 after default branch switch to master`
- 已 push：`bdec7ff..ef40bd7  master -> master`

## 3. 前置项状态表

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
| 默认分支 | 已关闭 |
| 宽文档正常 fail 样本 | 已关闭 |

## 4. 分阶段范围、回滚、责任和时限

- D0：只评审，现已收口
- D1：优先做多 workflow 隔离和 `workflow_id + message_id` 幂等键
- 其后才考虑 Web/IM、存储替换、可调度超时
- 回滚：运行时回退到 `mvp-0.3.4-real-hardening` / `a7bd9a8`；旧 tag 不移动
- D1 实施责任人：实现侧
- 当前：阶段 D 尚未实施

## 5. 请判断

1. 默认分支是否可以视为已关闭？
2. D0 是否可以改为“收口完成，可进入阶段 D 实施”？
3. 是否同意下一步只进入 D1：多 workflow 隔离和幂等键，而不是同时做 Web/IM、Redis/S3、可调度超时？
