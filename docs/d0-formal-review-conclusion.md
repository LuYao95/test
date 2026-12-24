# D0 阶段正式评审结论

结论：D0 收口完成，可进入阶段 D 的 D1 实施；阶段 D 其余范围不并行开工。

运行时基线：`a7bd9a8` / `mvp-0.3.4-real-hardening`  
当前远程 `master`：docs-only 领先运行时基线  
GitHub 默认分支：`master`  
阶段 D 实施：仅进入 D1，做多 workflow 隔离和幂等键。Web/IM、存储替换、可调度超时不并行开工。

本结论依据 DeepSeek 对 D0 执行证据的判定落库：默认分支关闭后，更新本文件并解除 D0 实施禁令。实现侧不能直接与 DeepSeek 对话。D1 已按限定范围实施，结论见 `docs/d1-formal-review-conclusion.md`。

## 通过依据

- clarify-4 具体漏检已关闭，有测试和真实澄清路径回归。
- `0.3.4` 已打 tag 并 push，旧 tag 未移动。
- D0 设计文档和评审材料已提交。
- 公开仓库未发现 `.env`、`artifacts/`、`logs/`、`llm_traces/`、完整 `raw_output` 入库。
- DeepSeek 已接受 D0 三件事执行证据。
- GitHub 默认分支已由仓库所有者切换到 `master`，未 force push `main`。

## D 实施前置条件

1. 默认分支处理：优先将 GitHub 默认分支切换到 `master`；不得 force push `main`。  
   无权限时，记录责任人、时限和 README 说明，作为未关闭项。
2. 补一条正常宽文档审查 fail 样本，要求 `generation_status` 非空、`verdict=fail` 或升级 `resolve`；  
   或书面接受 `wf-034-wide` 的覆盖缺口并给出替代验证。
3. D0 设计文档需覆盖并评审确认：
   - 多 workflow 隔离与 `workflow_id + message_id` 幂等键
   - Web/IM 人类队列接口与 CLI 兼容
   - 消息总线/对象存储替换点
   - 超时可调度化
   - 回滚与权限矩阵
   - 迁移兼容：旧工件、审计日志、trace 处理
   - 真实集成测试继续手动或受控 CI 的门槛
   - trace/`raw_output` 不入公开仓库
4. 明确分阶段范围、回滚方案、责任人和时限。
5. 真实集成测试继续手动，不默认进 CI；`--auto-human` 仍为测试专用。
6. 运行时基线保持 `a7bd9a8` / `mvp-0.3.4-real-hardening`；docs commit 不改运行时，旧 tag 不移动。

## 分阶段范围

- D0：只评审，不实施。现已收口。
- D1：只做多 workflow 隔离和 `workflow_id + message_id` 幂等键。完成标准见 `docs/d1-acceptance.md`。
- 其后才考虑人类队列 Web/IM、存储替换、可调度超时。

当前不并行开工：Web/IM、Redis/S3、可调度超时。`main` 仍保留为历史分支，不等于已删除。

## 回滚方案

- 工件只追加版本。
- 回滚单位是 workflow。
- 已完成 workflow 不自动重开。
- 运行时基线回退到 `mvp-0.3.4-real-hardening` / `a7bd9a8`。
- 旧 tag 不移动。

## 宽文档正常 fail 样本

已补跑，未改代码，不打新 tag。

```bash
python -m orchestrator.run --doc examples/sample_doc_wide.md --real-llm --auto-human --workflow-id wf-d0-wide-fail
```

```json
{
  "workflow_id": "wf-d0-wide-fail",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

- `generation_status` 非空
- `verdict=fail`
- 3 轮修订后升级 `resolve`
- 首轮 fail 原因：Cookie 过期清除、域名标签长度/非 ASCII/中间空格、锁定期间格式非法请求等范围内规则缺少用例
- 没有误 pass

该样本关闭“正常宽文档审查 fail 路径未覆盖”缺口。`wf-034-wide` 仍保留为编写校验失败提前升级的对照记录。

## 默认分支处理结果

核对日期：2026-12-24。仓库所有者已将 GitHub 默认分支切换到 `master`。

- GitHub API：`default_branch` = `master`
- `git remote show origin`：`HEAD branch: master`
- `origin/HEAD` 与 `origin/master` 均指向当前 `master`
- `origin/main` 仍停在 `cb447e9`，与 `master` 已分叉；未 force push `main`，也未删除 `main`
- README 已改为：默认分支是 `master`

## 前置项状态表

核对日期：2026-12-24。设计项的“已关闭”只表示 D0 设计已覆盖并评审确认，不表示阶段 D 已实施。

| 前置项 | 状态 | 说明 |
|---|---|---|
| 多 workflow 隔离 | 已关闭 | D0 设计已确认；D1 已实现同 Runtime 连续运行隔离，未做分布式并行调度 |
| 幂等键 | 已关闭 | D1 已改为 `(workflow_id, message_id)`；旧库迁移到 `legacy` 分区 |
| Web/IM | 已关闭 | 设计已确认人类队列接口与 CLI 兼容；当前仍是 CLI |
| 存储替换 | 已关闭 | 设计已确认本地文件到对象存储/消息总线的替换点；当前仍是本地文件 |
| 可调度超时 | 已关闭 | 设计已确认从单进程同步改为可调度；当前仍是单进程超时 |
| 回滚权限 | 已关闭 | 设计已确认回滚粒度和权限矩阵；当前仍是本地单用户 |
| 迁移 | 已关闭 | 设计已确认旧工件、审计日志、trace 处理；当前尚未迁移 |
| 真实集成手动 | 已关闭 | 继续手动，不默认进 CI |
| `--auto-human` 测试专用 | 已关闭 | README 与 D0 结论均标明测试专用 |
| trace/`raw_output` 不入库 | 已关闭 | `git ls-files` 仅有 `artifacts/.gitkeep`、`logs/.gitkeep` |
| 默认分支 | 已关闭 | GitHub 默认分支已切到 `master`；未 force push `main` |
| 宽文档正常 fail 样本 | 已关闭 | `wf-d0-wide-fail`：`generation_status=draft_ready`，`verdict=fail`，无误 pass |

据此，D0 前置项全部关闭。阶段 D 仅进入 D1。Web/IM、存储替换、可调度超时仍未实施。

## 当前未关闭项

- 无 D0 前置未关闭项。
- D1 代码已在工作区实现，待提交评审。
- Web/IM、存储替换、可调度超时不在 D1 范围。

## 责任与时限

- 默认分支切换：已由仓库所有者完成。
- 宽文档正常 fail 样本：已由实现侧补跑关闭。
- D1 实施：由实现侧执行；范围先做多 workflow 隔离和 `workflow_id + message_id` 幂等键。
- 阶段 D 回滚：运行时回退到 `mvp-0.3.4-real-hardening` / `a7bd9a8`。
