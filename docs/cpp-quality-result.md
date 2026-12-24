# 阶段 C++ 质量门禁结果

记录日期：2026-12-24

## 目标

在不改 Schema 字段语义、不改状态机转换、不放宽 `coverage_matrix` / `return_items` 校验的前提下，补上 C+ 有条件通过后的质量门禁。

## 已完成

- 需求审查分级校验：`blocking_count` / `major_count` / `minor_count` 必须与 issues 一致；有 blocker 必须 `blocked`；major 不得静默
- 用例内部长度一致性检查：标注长度与实际字符串长度不一致时，编写输出或 `verdict=pass` 会被拒绝
- 用例数值/状态一致性检查：步骤与预期的失败次数、锁定时长不得冲突，单条预期不得同时写成登录成功和失败
- 逐条 major 必须写入澄清问题或假设
- `verdict=pass` 时，文档已写明的核心路径缺失会被拒绝
- 编写首轮临时限制 8 到 12 条用例，用于避免 JSON 截断
- `verdict=pass` 时不得带 `defects`
- 审查口径量化：核心路径固定为成功登录、失败提示、锁定、解锁、会话过期；范围内未覆盖的验收标准不得仅因核心路径已覆盖而 pass
- `--auto-human` 优先按 `issue_id` 映射，README 标明仅用于测试和演示
- 保留宽文档 `examples/sample_doc_wide.md` 作为负向真实测试

## pytest

```text
56 passed, 1 skipped, 1 warning
```

## 真实运行

### 核心文档 pass

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-cpp-pass-v8
```

```json
{
  "workflow_id": "wf-cpp-pass-v8",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 0
}
```

编写 12 条用例，长度标注与实际字符串一致，审查 `gaps=[]`、`defects=[]`。

### 宽文档负向

```bash
python -m orchestrator.run --doc examples/sample_doc_wide.md --real-llm --auto-human --workflow-id wf-cpp-wide-neg
```

```json
{
  "workflow_id": "wf-cpp-wide-neg",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "partial",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 1
}
```

首轮审查因多端会话、禁用账号、回跳参数、Cookie 清除等范围内规则缺少用例而 `fail`。修订时编写输出长度校验失败，升级人工。没有误 pass。

### 澄清可见路径

```bash
python -m orchestrator.run --doc examples/sample_doc.md --real-llm --auto-human --workflow-id wf-cpp-clarify-v3
```

```json
{
  "workflow_id": "wf-cpp-clarify-v3",
  "state": "COMPLETED",
  "req_review_status": "blocked",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

实际路径：

```text
需求审查 blocked
→ 人工澄清
→ 用例编写 draft_ready
→ 审查可见 clarification_ref
→ 连续 fail
→ 升级人工 resolve
```

审查输入包含 `artifacts/wf-cpp-clarify-v3/clarification/cr-001.json`。审查已使用澄清结论，例如“失败计数按规范化邮箱累计”，没有再把锁定策略未定义本身当作 fail 主因。fail 主要来自澄清仍未覆盖的邮箱规范化、非法格式是否计数，以及用例预期超出澄清范围。

## 后续澄清路径重跑

自动澄清补全邮箱格式、锁定时长、空密码和会话过期回答后，又重跑了：

- `wf-cpp-clarify-v4`
- `wf-cpp-clarify-v5`
- `wf-cpp-clarify-v6`

三次都仍是 `blocked → 澄清 → 审查 fail → 修订 3 轮 → 升级`。澄清回答已经能回应邮箱格式和锁定策略，审查也不再把“锁定策略未定义”当作主因。最终 fail 主要来自用例步骤不可执行、解锁后计数清零覆盖不足，以及会话过期时长仍不够具体。

## 仍需注意

- `--auto-human` 仍是测试专用，不能替代人工澄清
- 宽文档负向测试证明审查仍会 fail，但修订轮也可能因编写长度校验失败而提前升级
- 歧义文档在澄清后仍可能连续 fail，这是审查保持严格，不是门禁回退
- tag `mvp-0.3-real-hardening` 已打，指向 `7b735d8`
- 本次提交后打 tag `mvp-0.3.1-real-hardening`，不移动旧 tag
- 阶段 D 尚未开始
