# P1 收口执行证据

请根据以下证据判断：clarify-4 是否关闭、`mvp-0.3.4-real-hardening` 是否可作为新运行时基线、D0 是否可进入评审。不要假设未写出的能力已经完成。阶段 D 实施尚未开始。

日期：2026-12-24  
当前 HEAD：`a7bd9a8`  
当前运行时 tag：`mvp-0.3.4-real-hardening`  
远程 `master`：`a7bd9a8`  
工作区：证据文档写出前为干净；本文写出后尚未再提交

## 1. implementation-status.md 更新摘要

已写明：

- P1 有条件通过，不是稳定封版
- `0.3.3` / `bd950cd` 为 P1 运行时基线
- clarify-4 修复后进入 `0.3.4`
- 阶段 D 实施未开始

对应提交：

- docs commit：`311a0c3` `docs: record P1 conditional pass and unclosed clarify-4 risk`
- 该 docs commit 只改文档，未改运行时 / Schema / prompt
- 未打 `mvp-0.3.3-docs`
- `mvp-0.3.3-real-hardening` 仍指向 `bd950cd`

## 2. docs commit hash

`311a0c32c307249619d838cfa9865da7d2993364`

当时：

- `master` 最新 commit：`311a0c3`
- `mvp-0.3.3-real-hardening` 指向：`bd950cd`
- 运行时基线是 `bd950cd`，docs commit 不改变运行时

## 3. push 前安全检查

`git ls-files` 关键结果：

```text
artifacts/.gitkeep
config/llm.env.example
logs/.gitkeep
```

- `.env` 存在于本地，但被 `.gitignore` 忽略，且从未进入 git 历史
- `artifacts/**`、`logs/**` 被忽略；`llm_traces` 位于 `artifacts/` 下
- 已跟踪文件中未发现真实 API Key
- `config/llm.env.example` 的 Key 为空
- 公开仓库：`LuYao95/test`，`visibility=public`
- 默认分支仍是 `main`；本次代码推送到 `master`

未发现 `.env`、完整 `raw_output`、artifacts traces 入库。

## 4. 0.3.3 push 结果

- `master`：`0411772..311a0c3`
- `mvp-0.3.3-real-hardening` 已推送到远程，指向 `bd950cd`
- 旧 tag 未移动

## 5. clarify-4 修复

### 修复内容

- `orchestrator/human.py`：套话、空回答、答非所问、未覆盖问题主题的澄清回答，在进入编写前拒绝
- `orchestrator/validator.py`：`verdict=pass` 时，澄清已给出的锁定 / 解锁 / 会话过期路径必须有对应可执行用例；套话澄清不得 pass
- `orchestrator/state_machine.py`：审查覆盖校验带上 `clarification_notes`
- `agents/test_case_reviewer/prompt.txt`：澄清问题已提出的主题，不得因原文未写而 pass

### 新增测试

- `test_fallback_clarification_answer_is_rejected`
- `test_compound_clarification_missing_session_is_rejected`
- `test_complete_session_clarification_is_accepted`
- `test_pass_missing_clarified_session_path_is_rejected`

pytest：

```text
67 passed, 1 skipped, 1 warning
```

### 真实模式重跑

```bash
python -m orchestrator.run --doc examples/sample_doc.md --real-llm --auto-human --workflow-id wf-034-clarify
```

```json
{
  "workflow_id": "wf-034-clarify",
  "state": "COMPLETED",
  "req_review_status": "blocked",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 0
}
```

核对结果：

- 澄清回答完整，会话问题得到“会话有效期 2 小时，过期后访问受保护页面重定向到登录页”
- 没有出现“按当前需求文档已写明规则执行”的套话
- 用例覆盖锁定、解锁、会话过期
- 审查 `gaps=[]`、`defects=[]`
- 长度与数值一致性检查无错误

补充回归：

```json
{
  "workflow_id": "wf-034-pass",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 1
}
```

```json
{
  "workflow_id": "wf-034-wide",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": null,
  "verdict": null,
  "human_decision": "resolve",
  "revision_attempt": 0
}
```

宽文档没有误 pass。本次是编写两次把 `Passw0rd` 标成 9 位，长度检查拒绝后升级。这是编写输出不合格，不是审查放宽。

## 6. 0.3.4 结果

- commit：`a7bd9a85b35e7fb0f7e56236cfe5cb52d5948089`
- message：`fix: reject incomplete clarification answers and missing clarified paths`
- tag：`mvp-0.3.4-real-hardening` 指向 `a7bd9a8`
- 已 push `master` 和该 tag
- `mvp-0.3.3-real-hardening` 仍指向 `bd950cd`，未移动
- 本次修复改了运行时，因此打了 `real-hardening` tag

## 7. 未关闭风险

- 真实 LLM 仍有波动
- `--auto-human` 仍是测试专用
- 宽文档编写仍可能因长度标注错误提前升级
- 集成测试仍只校验配置可加载，不覆盖真实三 Agent 闭环
- D0 设计尚未完成评审
- 阶段 D 实施仍禁止

## 请你判断

1. clarify-4 漏检是否可以视为已关闭？
2. `mvp-0.3.4-real-hardening` / `a7bd9a8` 是否可作为新的运行时基线？
3. D0 是否可以进入评审，且评审通过前继续禁止阶段 D 实施？
