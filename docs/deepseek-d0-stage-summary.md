# D0 卫生动作与评审准备阶段总结

请根据以下材料判断：本阶段是否完成、D0 是否可以正式评审、下一步该做什么。不要假设未写出的能力已经完成。阶段 D 实施尚未开始。

日期：2026-12-24  
当前 HEAD：`dd27501`  
远程 `master`：`dd27501`  
运行时基线：`a7bd9a8` / `mvp-0.3.4-real-hardening`  
工作区：干净

说明：`docs/deepseek-d0-hygiene-status.md` 写于 push 失败当时，其中“尚未 push”已经过时。以本文为准。

## 1. 本阶段要做的事

按你上一轮要求：

1. 提交证据文档
2. 处理默认分支
3. 启动 D0 评审
4. 继续禁止阶段 D 实施

## 2. 已完成

### 2.1 证据文档与 docs-only 提交

已提交，未改运行时 / Schema / prompt，未打新 `real-hardening` tag，未打 `0.3.4-docs`。

| commit | 说明 |
|---|---|
| `ad3e7f3` | `docs: add 0.3.4 evidence and review notes` |
| `5d89ecb` | `docs: prepare D0 review packet and default-branch note` |
| `dd27501` | `docs: record D0 hygiene status and blocked push` |

相对运行时基线 `a7bd9a8`，新增或修改的只有文档和 README。

### 2.2 push

第一次 push 因 GitHub 连接失败未成功。之后已重新 push 成功。

- 远程 `master`：`dd27501`
- 本地与远程一致
- 运行时基线仍是 `a7bd9a8` / `mvp-0.3.4-real-hardening`
- 旧 tag 未移动

### 2.3 README 说明

README 已写明：

- 公开仓库：`https://github.com/LuYao95/test`
- 开发分支：`master`
- 默认分支目前仍是 `main`，请显式查看 `master` 或 `mvp-0.3.4-real-hardening`
- 不要把 `.env`、`artifacts/`、`logs/`、完整 `raw_output` 提交进仓库

### 2.4 D0 评审材料

已准备，但评审尚未完成，结论还不是“通过”。

- 设计文档：`docs/d0-phase-d-design.md`
- 评审材料：`docs/d0-review-packet.md`

材料已写入：

- D 实施前置条件
- 分阶段范围
- 回滚方案
- 覆盖缺口：`wf-034-wide` 是编写长度校验失败提前升级，`generation_status=null`、`verdict=null`，未覆盖正常宽文档审查 fail
- 真实集成测试继续手动
- `--auto-human` 测试专用
- trace / `raw_output` 不入库
- 默认分支未收口

实现侧建议结论是“有条件通过，不可实施”。这只是提交给评审的建议，不是评审通过。

## 3. 未完成

### 3.1 默认分支未切换

- 公开仓库 `LuYao95/test`，`visibility=public`
- GitHub 默认分支仍是 `main`，指向 `cb447e9`
- 实际代码在 `master`，指向 `dd27501`
- `main` 与 `master` 已分叉，`git rev-list --left-right --count origin/main...origin/master` 为 `1 9`
- 因此不能把 `master` 快进推到 `main`
- 切换默认分支需要 GitHub 仓库设置权限；当前环境没有可用的 `gh`
- 未 force push `main`

### 3.2 D0 正式评审未完成

评审材料已提交，但还没有你给出的通过 / 有条件通过 / 退回结论。

### 3.3 阶段 D 实施仍禁止

未实施多 workflow 并行、Web/IM、Redis/S3、可调度超时。

## 4. 是否有新增运行时修复

没有。本阶段只有文档和 README 变更，不打新 tag。

## 5. 当前基线关系

| 项 | 指向 |
|---|---|
| 运行时基线 tag `mvp-0.3.4-real-hardening` | `a7bd9a8` |
| 远程 / 本地 `master` | `dd27501` |
| 默认分支 `main` | `cb447e9` |

`master` 比运行时 tag 多了 3 个 docs commit。docs commit 不改变运行时。

## 6. 未关闭项

1. 切换默认分支到 `master`，或决定如何处理已分叉的 `main`
2. D0 正式评审尚未给出通过 / 有条件通过 / 退回
3. 宽文档正常审查 fail 覆盖缺口仍待评审决定是否补样
4. 阶段 D 实施仍禁止

## 7. 请你判断

1. 本阶段卫生动作是否可以视为“证据文档已提交并 push，默认分支仅完成 README 说明、尚未切换”？
2. 在默认分支仍是 `main` 的情况下，D0 是否可以正式开始评审？
3. 默认分支应切到 `master`，还是另做 `main` 同步方案？
4. 是否必须先补一条正常宽文档审查 fail 样本，再允许 D0 通过？
5. D0 评审通过前，是否继续禁止阶段 D 实施？
