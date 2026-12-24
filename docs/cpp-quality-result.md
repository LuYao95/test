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

tag `mvp-0.3.1-real-hardening`（`b9da4ef`）重跑：

```text
56 passed, 1 skipped, 1 warning
```

补测试后：

```text
58 passed, 1 skipped, 1 warning
```

默认不跑真实 API。集成测试带 `@pytest.mark.integration`，只有设置 `MAS_RUN_INTEGRATION=1` 才会执行。

## tag 代码重跑

以下三条真实运行都在 `b9da4ef` / `mvp-0.3.1-real-hardening` 上执行，工作区干净。

### 核心文档 pass

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-tag-pass
```

```json
{
  "workflow_id": "wf-tag-pass",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 2
}
```

首轮审查因锁定期间正确密码、解锁后计数从 1 重计等范围内缺口 fail。修订 2 轮后 `cs-001-v3` 共 12 条用例，长度标注与实际字符串一致，审查 `gaps=[]`、`defects=[]`。

### 宽文档负向

```bash
python -m orchestrator.run --doc examples/sample_doc_wide.md --real-llm --auto-human --workflow-id wf-tag-wide
```

```json
{
  "workflow_id": "wf-tag-wide",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

首轮审查因多端会话、禁用账号、回跳参数、公开路径等范围内规则缺少用例而 `fail`。修订 3 轮后仍 fail，升级人工 resolve。没有误 pass。

### 澄清闭环

```bash
python -m orchestrator.run --doc examples/sample_doc.md --real-llm --auto-human --workflow-id wf-tag-clarify
```

```json
{
  "workflow_id": "wf-tag-clarify",
  "state": "COMPLETED",
  "req_review_status": "blocked",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 1
}
```

实际路径：

```text
需求审查 blocked
→ 人工澄清
→ 用例编写 draft_ready
→ 审查可见 clarification_ref
→ 首轮 fail（用例时间点/前置条件缺陷）
→ 修订 1 轮
→ 审查 pass
→ 最终验收 approve
```

审查输入包含 `artifacts/wf-tag-clarify/clarification/cr-001.json`。澄清结论已写入锁定 5 次/15 分钟、统一失败提示、邮箱格式和会话 2 小时。首轮 fail 不再把“锁定策略未定义”当作主因，而是指出 TC-003/TC-004 锁定时刻不可判定、TC-005 会话过期时刻写错、TC-007 非法格式累计次数矛盾。修订后 `review-cs-001-v2` 为 `pass`，`gaps=[]`、`defects=[]`。

此前 `wf-cpp-clarify-v4` 到 `v6` 连续 fail，主要是会话过期时长、空密码计数和解锁后计数重置仍不够具体。tag 代码这次跑通了澄清后 pass，说明自动澄清映射和审查口径已经能支撑该闭环；真实 LLM 仍可能波动。

## 仍需注意

- `--auto-human` 仍是测试专用，不能替代人工澄清
- 宽文档负向测试证明审查仍会 fail
- 核心文档和澄清文档都可能需要修订轮，不能把单次首轮 pass 当作稳定承诺
- tag `mvp-0.3-real-hardening` 指向 `7b735d8`，不移动
- tag `mvp-0.3.1-real-hardening` 指向 `b9da4ef`
- 阶段 D 尚未开始
