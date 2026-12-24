# 实现现状

记录日期：2026-12-24

## 当前阶段

阶段 C++ 质量门禁已落地。tag `mvp-0.3.1-real-hardening` 指向 `b9da4ef`。在该 tag 代码上重跑后：核心文档真实 pass、宽文档负向真实 fail、歧义文档澄清路径达到 `blocked → 澄清 → 审查 pass → approve → COMPLETED`。默认仍走 Mock；配置 `.env` 后可用 `--real-llm`。阶段 D 尚未开始。

## 最近一次 pytest

tag 代码 `b9da4ef` 重跑：

```text
56 passed, 1 skipped, 1 warning
```

补测试后：

```text
58 passed, 1 skipped, 1 warning
```

跳过项是默认关闭的真实 API 集成测试。只有设置 `MAS_RUN_INTEGRATION=1` 才会执行。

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
| 真实 pass 路径 | tag 代码重跑 `wf-tag-pass`：pass → approve → COMPLETED |
| 宽文档负向真实测试 | tag 代码重跑 `wf-tag-wide`：fail，未误 pass |
| 真实澄清可见路径 | tag 代码重跑 `wf-tag-clarify`：blocked → 澄清 → 审查可见 clarification_ref → 修订后 pass |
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
| git tag `mvp-0.3.1-real-hardening` | 已打，指向 `b9da4ef` |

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
- 真实 LLM 仍有波动：`wf-tag-pass` 经过 2 轮修订后才 pass；`wf-tag-clarify` 首轮审查因用例时间点/前置条件缺陷 fail，修订 1 轮后 pass
- 当前超时实现针对单进程同步调用
- 阶段 D 的多文档并行、Web 队列、Redis/S3/A2A/MCP 尚未开始
