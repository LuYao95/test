# D0 阶段正式评审结论

结论：有条件通过，不可实施。

运行时基线：`a7bd9a8` / `mvp-0.3.4-real-hardening`  
当前远程 `master`：`f7a92d7`（docs-only 领先运行时基线）  
阶段 D 实施：继续禁止，直到下列前置条件全部关闭。

本结论依据 DeepSeek 对 D0 评审材料的正式判定落库。实现侧不能直接与 DeepSeek 对话。

## 通过依据

- clarify-4 具体漏检已关闭，有测试和真实澄清路径回归。
- `0.3.4` 已打 tag 并 push，旧 tag 未移动。
- D0 设计文档和评审材料已提交。
- 公开仓库未发现 `.env`、`artifacts/`、`logs/`、`llm_traces/`、完整 `raw_output` 入库。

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

- D0：只评审，不实施。
- D1：若前置条件关闭，优先做多 workflow 隔离和幂等键。
- 其后才考虑人类队列 Web/IM、存储替换、可调度超时。

当前不实施：多 workflow 并行、Web/IM、Redis/S3、可调度超时。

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

当前环境没有 `gh`，无法调用 GitHub 设置接口。默认分支仍是 `main`，代码在 `master`，两者已分叉。未 force push `main`。

- 责任人：仓库所有者，需有 GitHub 设置权限
- 时限：阶段 D 实施前
- README 已说明：默认分支切换完成前，请显式查看 `master` 或 `mvp-0.3.4-real-hardening`

## 前置项状态表

核对日期：2026-12-24。设计项的“已关闭”只表示 D0 设计已覆盖并评审确认，不表示阶段 D 已实施。

| 前置项 | 状态 | 说明 |
|---|---|---|
| 多 workflow 隔离 | 已关闭 | `docs/d0-phase-d-design.md` 第 2 节已覆盖；D0 只评审不实施 |
| 幂等键 | 已关闭 | 设计已确认 `workflow_id + message_id`；当前实现仍是单进程 `message_id` |
| Web/IM | 已关闭 | 设计已确认人类队列接口与 CLI 兼容；当前仍是 CLI |
| 存储替换 | 已关闭 | 设计已确认本地文件到对象存储/消息总线的替换点；当前仍是本地文件 |
| 可调度超时 | 已关闭 | 设计已确认从单进程同步改为可调度；当前仍是单进程超时 |
| 回滚权限 | 已关闭 | 设计已确认回滚粒度和权限矩阵；当前仍是本地单用户 |
| 迁移 | 已关闭 | 设计已确认旧工件、审计日志、trace 处理；当前尚未迁移 |
| 真实集成手动 | 已关闭 | 继续手动，不默认进 CI |
| `--auto-human` 测试专用 | 已关闭 | README 与 D0 结论均标明测试专用 |
| trace/`raw_output` 不入库 | 已关闭 | `git ls-files` 仅有 `artifacts/.gitkeep`、`logs/.gitkeep` |
| 默认分支 | 未关闭 | 默认分支仍是 `main`，代码在 `master`，无 `gh` 权限，未 force push |
| 宽文档正常 fail 样本 | 已关闭 | `wf-d0-wide-fail`：`generation_status=draft_ready`，`verdict=fail`，无误 pass |

据此，默认分支是当前唯一未关闭的仓库设置项。阶段 D 实施仍禁止。

## 当前未关闭项

- 默认分支仍为 `main`，与 `master` 已分叉。
- 阶段 D 实施禁止。

## 责任与时限

- 默认分支切换：由有 GitHub 仓库设置权限的人执行，责任人为仓库所有者；时限为阶段 D 实施前。
- 宽文档正常 fail 样本：由实现侧补跑或书面接受；时限为阶段 D 实施前。
- 阶段 D 实施：前置条件全部关闭前不得开工。
