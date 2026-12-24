# 阶段 C++ 当前实现状态

请根据以下材料判断：C++ 是否收口、`mvp-0.3.2-real-hardening` 是否可作为当前基线、下一步该做什么。不要假设未写出的能力已经完成。阶段 D 尚未开始。

日期：2026-12-24  
仓库：`d:\util_list\collaboration`  
当前 HEAD：`49f9d7e`  
工作区：干净  
远程：尚未 push

## 1. 系统是什么

产品文档审查与测试用例生成多智能体协作系统：

- 1 个编排器 + 3 个角色 Agent
  - `requirement_reviewer`：审查产品文档，输出 `overall_status`
  - `test_case_writer`：编写测试用例，输出 `generation_status`
  - `test_case_reviewer`：审查测试用例，输出 `verdict`
- Agent 不直连，只通过编排器、结构化消息和共享工件协作
- 编排器只读封闭字段：`overall_status` / `generation_status` / `verdict` / 人类 `decision`
- 人类只介入：阻塞澄清、最终验收、异常裁决
- 默认 Mock；配置 `.env` 后可用 `--real-llm` 调用 `deepseek-chat`

## 2. 上次你要求的下一步

上次要求：先不要进入阶段 D；先把 tag 与验收代码对齐；用 tag 代码重跑 pytest 和三条真实路径；收口歧义文档澄清闭环；补测试并更新现状文档。

已按这个顺序完成：

1. 旧 tag 不移动。
2. 补提交 `b9da4ef`，打 `mvp-0.3.1-real-hardening`。
3. 在该 tag 代码、工作区干净的前提下重跑 pytest 和三条真实路径。
4. 歧义文档澄清路径已跑通 `blocked → 澄清 → 审查 pass`。
5. 补了澄清相关单测，并更新现状文档。
6. 再提交 `49f9d7e`，打新 tag `mvp-0.3.2-real-hardening`。
7. 阶段 D 未开始。

## 3. Git / tag 对齐

| tag | 指向 commit | 说明 |
|---|---|---|
| `mvp-0.3-conditional` | 既有基线 | 未移动 |
| `mvp-0.3-real-hardening` | `7b735d8` | 未移动 |
| `mvp-0.3.1-real-hardening` | `b9da4ef` | 真实重跑所用代码 |
| `mvp-0.3.2-real-hardening` | `49f9d7e` | 当前 HEAD，含补测和文档 |

三条真实运行是在 `b9da4ef` 上做的。`49f9d7e` 只增加了测试、README 集成说明和现状文档，没有改编排器、Schema 或 Agent prompt。

## 4. pytest

在 `b9da4ef` 上：

```text
56 passed, 1 skipped, 1 warning
```

补测试后，当前 `49f9d7e`：

```text
58 passed, 1 skipped, 1 warning
```

跳过项是默认关闭的真实 API 集成测试。只有设置 `MAS_RUN_INTEGRATION=1` 才会执行。

新增测试：

- `test_auto_human_mapping_covers_common_issue_ids`：核对常见 `issue_id` 映射，以及锁定、空密码、会话过期回答
- `test_clarified_lock_policy_does_not_fail_review`：澄清写入后，审查输入能看到澄清结论，且不会再因“锁定策略未定义” fail

真实集成测试运行说明：

```bash
set MAS_RUN_INTEGRATION=1
pytest tests/test_llm_gateway_contract.py::test_real_llm_integration_skipped_without_key -v
```

## 5. 三条真实路径

以下三条都在 tag `mvp-0.3.1-real-hardening` / `b9da4ef` 上执行。模型：`deepseek-chat`，参数：`--real-llm --auto-human`。

### 5.1 核心文档 pass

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

### 5.2 宽文档负向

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

首轮审查因多端会话、禁用账号、回跳参数、公开路径等范围内规则缺少用例而 fail。修订 3 轮后仍 fail，升级人工 resolve。没有误 pass。

### 5.3 歧义文档澄清闭环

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

审查输入包含 `artifacts/wf-tag-clarify/clarification/cr-001.json`。澄清结论已写入：

- 同一邮箱连续失败 5 次后锁定 15 分钟，到期自动解锁，失败计数清零
- 失败时统一提示“邮箱或密码错误”
- 邮箱格式规则，非法格式不计入失败次数
- 登录成功后进入首页并建立会话，测试约定会话有效期 2 小时

首轮 fail 不再把“锁定策略未定义”当作主因，而是指出：

- TC-003 / TC-004 锁定时刻不可判定
- TC-005 会话过期时刻写错
- TC-007 非法格式累计次数矛盾

修订后 `review-cs-001-v2` 为 `pass`，`gaps=[]`、`defects=[]`。

此前 `wf-cpp-clarify-v4` 到 `v6` 连续 fail，主要是会话过期时长、空密码计数和解锁后计数重置仍不够具体。这次 tag 代码已跑通澄清后 pass。

## 6. 已落地的质量门禁

契约字段语义未改。新增的是运行时业务约束：

- `verdict=pass` 时必须覆盖追溯矩阵中的全部 `requirement_id`
- `verdict=fail` 时每条 `return_items` 必须有非空 `reason` 和 `suggested_fix`
- `verdict=pass` 时不得包含 `defects`
- 需求审查计数必须与 issues 严重级别一致；major 不得静默
- 用例标注长度必须与实际字符串长度一致
- 失败次数、锁定时长不得互相矛盾
- `verdict=pass` 时，文档已写明的核心路径必须有对应可执行用例
- 编写首轮临时限制 8 到 12 条，用于避免 JSON 截断
- 审查可见 `clarification_notes` / `clarification_ref`
- 答非所问的澄清会被拒绝

## 7. 仍需如实说明的限制

- `--auto-human` 仍是测试专用，不能替代人工澄清
- 真实 LLM 仍有波动：核心文档这次不是首轮 pass，而是修订 2 轮后 pass；澄清文档也是首轮 fail、修订 1 轮后 pass
- 单次首轮 pass 不能当作稳定承诺
- 编写 8 到 12 条是防截断的临时策略，不是长期质量上限
- 当前超时实现针对单进程同步调用
- Redis / S3 / Web / A2A / MCP、多文档并行尚未开始

## 8. 请你判断

1. 以 `mvp-0.3.2-real-hardening`（`49f9d7e`）为当前基线，C++ 是否可以视为收口？
2. 澄清路径这次已达到 `blocked → 澄清 → 审查 pass`，是否还要求再连续跑几次，证明不是单次运气？
3. 在上述限制仍存在的前提下，是否允许开始讨论阶段 D，还是必须先把真实路径做成更稳定的首轮/少修订通过？
