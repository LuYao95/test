# 实现现状

记录日期：2026-12-24

## 当前阶段

阶段 C++ 为**有条件收口 / 工程收口**，不是稳定质量封版。P1 **有条件通过**：补样完成、阻塞误拒已修，但 D 实施前门槛未满足。阶段 D 实施尚未开始。

- 真实路径验收证据绑定 `mvp-0.3.1-real-hardening` / `b9da4ef`
- `mvp-0.3.2-real-hardening` / `49f9d7e` 为补测与文档基线
- P0 文档快照：`mvp-0.3.2-docs` / `0411772`
- **运行时基线：`bd950cd` / `mvp-0.3.3-real-hardening`**
- 本次 docs commit 只更新文档，不改变运行时；不打新的 `real-hardening` tag
- `wf-p1-clarify-4` 仍是**未关闭 P0 风险**：澄清回答不完整时，审查仍可能 pass
- 默认仍走 Mock；配置 `.env` 后可用 `--real-llm`

## Tag 与 master 差异

- 运行时基线 tag `mvp-0.3.3-real-hardening` 指向 `bd950cd`
- 本次文档提交后，`master` 会领先该 tag 一个 docs commit
- docs commit 不改变运行时、Schema 或 prompt

## 最近一次 pytest

```text
63 passed, 1 skipped, 1 warning
```

跳过项是默认关闭的真实 API 集成测试。手动执行：

```bash
set MAS_RUN_INTEGRATION=1
pytest tests/test_llm_gateway_contract.py::test_real_llm_integration_skipped_without_key -v
```

结果：`1 passed`。该测试只校验配置可加载，不默认进 CI。

## P1 结论

详见 `docs/p1-stability-result.md`。

- 核心文档 `wf-p1-pass-1/2/3` 最终都 pass
- 澄清路径在修复前多次升级；修复后 `wf-p1-clarify-7`、`wf-p1-clarify-8` 达到 `blocked → 澄清 → 审查 pass`
- 宽文档 `wf-p1-wide-1` 保持 fail，没有误 pass
- 修复前失败样本已保留，没有只报成功
- `--auto-human` 仍是测试专用；复合问题和 issue_id 对调已补规则，但仍可能波动

## 文件树与职责

- `agents/*/prompt.txt`、`schema.json`：三角色契约，字段语义未改
- `agents/*/client.py`：真实 LLM 调用封装
- `llm/gateway.py`：统一网关，结构化输出、截断重试、trace、输入内容 hash
- `orchestrator/`：状态机、路由、Schema 校验、推理层覆盖/分级/长度一致性检查、幂等、审计、超时调度
- `examples/sample_doc_pass.md`：核心登录流正向文档
- `examples/sample_doc_wide.md`：宽范围负向文档
- `docs/p1-stability-result.md`：P1 补样记录
- `docs/d0-phase-d-design.md`：阶段 D0 设计，不含实施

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
| 真实 pass 路径 | 已验证，含 P1 `wf-p1-pass-3` |
| 宽文档负向真实测试 | 已验证，含 P1 `wf-p1-wide-1` 未误 pass |
| 真实澄清闭环 | 修复后 `wf-p1-clarify-7/8` 已 pass |
| 审查可见澄清结论 | 已实现 |
| 答非所问澄清拒绝 | 已实现，但套话回答仍可能漏检 |
| 用例长度一致性检查 | 已实现，并排除时钟 token 误判 |
| major 澄清问题匹配 | 已实现，支持改写后的中文问题 |
| clarify-4 漏检关闭 | **未关闭** |
| Redis/S3/Web/A2A/MCP | 未实现 |
| 阶段 D 实施 | 未开始 |

## 已知风险

- `--auto-human` 仍是测试专用
- 真实 LLM 仍有波动；澄清路径修复前多次 `fail → 3 轮 → resolve`
- **未关闭 P0：`wf-p1-clarify-4` 显示自动澄清不完整时，审查仍可能 pass**
- 编写首轮 8 到 12 条仍是防截断临时策略
- 当前超时实现针对单进程同步调用
- 阶段 D 的多文档并行、Web 队列、Redis/S3/A2A/MCP 尚未开始
- D0 设计可评审，评审通过前不实施
