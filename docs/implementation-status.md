# 实现现状

记录日期：2026-12-24

## 当前阶段

阶段 C++ 为**有条件收口 / 工程收口**，不是稳定质量封版。

- 真实路径验收证据绑定 `mvp-0.3.1-real-hardening` / `b9da4ef`
- `mvp-0.3.2-real-hardening` / `49f9d7e` 为补测与文档基线；相对 `b9da4ef` 只增加测试、README 和现状文档，没有改运行时、Schema 或 prompt
- 在 `49f9d7e` 运行时上完成 P0-1 真实回归 `wf-032-pass`：`verdict=pass`、`human_decision=approve`、`COMPLETED`
- 默认仍走 Mock；配置 `.env` 后可用 `--real-llm`
- 阶段 D 尚未开始；P1 稳定性补样和 D0 设计尚未开始

## 最近一次 pytest

tag 代码 `b9da4ef` 重跑：

```text
56 passed, 1 skipped, 1 warning
```

补测试后，`49f9d7e`：

```text
58 passed, 1 skipped, 1 warning
```

跳过项是默认关闭的真实 API 集成测试。只有设置 `MAS_RUN_INTEGRATION=1` 才会执行。

## P0-1 真实回归

运行时代码：`49f9d7e` / `mvp-0.3.2-real-hardening`  
对照基线：`b9da4ef` 上的 `wf-tag-pass`

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-032-pass
```

```json
{
  "workflow_id": "wf-032-pass",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 1
}
```

与 `b9da4ef` 上 `wf-tag-pass` 的最终结果一致：都是 `pass → approve → COMPLETED`。差异可解释：上次 `revision_attempt=2`，本次为 `1`，属于真实 LLM 波动。首轮审查因 TC-009 计数清零矛盾、缺少非法邮箱格式用例而 fail，没有误 pass。修订后 `cs-001-v2` 共 12 条用例，长度与数值一致性检查无错误，审查 `gaps=[]`、`defects=[]`。未发现需要运行时修复的问题。

## 文件树与职责

- `agents/*/prompt.txt`、`schema.json`：三角色契约，字段语义未改
- `agents/*/client.py`：真实 LLM 调用封装
- `llm/gateway.py`：统一网关，结构化输出、截断重试、trace、输入内容 hash
- `orchestrator/`：状态机、路由、Schema 校验、推理层覆盖/分级/长度一致性检查、幂等、审计、超时调度
- `examples/sample_doc_pass.md`：核心登录流正向文档
- `examples/sample_doc_wide.md`：宽范围负向文档
- `docs/cpp-quality-result.md`：C++ 质量门禁验证记录

## 契约对照

三个 Agent Schema、消息信封、人类决策 Schema 的字段名、枚举和 required 语义保持不变。

新增业务约束：

- `verdict=pass` 时，`coverage_matrix` 必须覆盖 `traceability_matrix` 中全部 `requirement_id`
- `verdict=fail` 时，每条 `return_items` 必须有非空 `reason` 和 `suggested_fix`
- `verdict=pass` 时不得包含 `defects`
- 需求审查计数必须与 issues 严重级别一致；major 不得静默
- 用例中标注的密码长度必须与实际字符串长度一致
- 同一步骤与预期中的失败次数、锁定时长不得互相矛盾
- `verdict=pass` 时，文档已写明的核心路径必须有对应可执行用例
- 编写首轮用例数量临时限制为 8 到 12 条，用于避免 JSON 截断

## 已实现 / 未实现

| 项 | 状态 |
|---|---|
| Mock 全链路 | 已实现 |
| 真实 fail / 升级路径 | 已验证 |
| 真实 pass 路径 | `b9da4ef` 上 `wf-tag-pass`：pass → approve → COMPLETED；`49f9d7e` 上 P0-1 `wf-032-pass` 同样最终 pass |
| 宽文档负向真实测试 | `b9da4ef` 上 `wf-tag-wide`：fail，未误 pass |
| 真实澄清可见路径 | `b9da4ef` 上 `wf-tag-clarify`：blocked → 澄清 → 审查可见 clarification_ref → 修订后 pass |
| 审查可见澄清结论 | 已实现 |
| 答非所问澄清拒绝 | 已实现 |
| 用例长度一致性检查 | 已实现 |
| 用例数值/状态一致性检查 | 已实现 |
| 核心路径缺失拒绝 pass | 已实现 |
| 逐条 major 不得静默 | 已实现 |
| 完整 raw_output Schema 回归 | 已实现 |
| 推理层覆盖与退回有效性检查 | 已实现 |
| 超时调度与审计 | 已实现，单测覆盖 |
| Redis/S3/Web/A2A/MCP | 未实现 |
| git tag `mvp-0.3-conditional` | 已打 |
| git tag `mvp-0.3-real-hardening` | 已打，指向 `7b735d8` |
| git tag `mvp-0.3.1-real-hardening` | 已打，指向 `b9da4ef`，真实路径验收证据绑定此 tag |
| git tag `mvp-0.3.2-real-hardening` | 已打，指向 `49f9d7e`，补测与文档基线 |

## 验收命令

```bash
pytest tests/ -v
python -m orchestrator.run --doc examples/sample_doc.md --mock --auto-human
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human
python -m orchestrator.run --doc examples/sample_doc_wide.md --real-llm --auto-human
python -m orchestrator.run --doc examples/sample_doc.md --real-llm --auto-human
```

真实集成测试：

```bash
set MAS_RUN_INTEGRATION=1
pytest tests/test_llm_gateway_contract.py::test_real_llm_integration_skipped_without_key -v
```

## 已知风险

- `--auto-human` 仍是测试专用；已补邮箱格式、锁定时长、空密码和会话过期的测试回答，未命中时回退关键词
- 编写首轮限制 8 到 12 条用例，是避免 JSON 截断的临时策略，不是长期质量上限
- 真实 LLM 仍有波动：`wf-tag-pass` 经过 2 轮修订后才 pass；`wf-032-pass` 经过 1 轮修订后 pass；`wf-tag-clarify` 首轮审查因用例时间点/前置条件缺陷 fail，修订 1 轮后 pass
- 核心路径和澄清路径都不是稳定首轮 pass，不能把单次结果当作稳定封版
- 真实 LLM 集成测试默认 skipped
- 当前超时实现针对单进程同步调用
- 远程 push 状态：本次文档提交后执行 P0-5
- 阶段 D 的多文档并行、Web 队列、Redis/S3/A2A/MCP 尚未开始
- P1 稳定性补样尚未开始：核心 2 次、澄清 2 次、宽负向 1 次
