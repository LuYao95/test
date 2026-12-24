# 实现现状

记录日期：2026-12-24

## 当前阶段

阶段 C+ 有条件通过：真实 pass 路径 `wf-real-pass-path-final-v2` 已达到 `verdict=pass`、`human_decision=approve`、`COMPLETED`，可作为核心路径 PoC。质量门禁尚未收口，下一步是 C++。默认仍走 Mock；配置 `.env` 后可用 `--real-llm`。

## 最近一次 pytest

```text
33 passed, 1 skipped, 1 warning
```

跳过项是默认关闭的真实 API 集成测试。

## 文件树与职责

- `agents/*/prompt.txt`、`schema.json`：三角色契约，字段语义未改
- `agents/*/client.py`：真实 LLM 调用封装
- `llm/gateway.py`：统一网关，结构化输出、截断重试、trace、输入内容 hash
- `orchestrator/`：状态机、路由、Schema 校验、推理层覆盖检查、幂等、审计、超时调度
- `examples/sample_doc_pass.md`：用于真实 pass 路径验证的核心登录流示例文档
- `docs/real-mode-review-diagnosis.md`：三轮 fail 诊断
- `docs/real-pass-path-result.md`、`docs/real-pass-path-result-v2.md`、`docs/real-pass-path-result-v3.md`：真实 pass 路径验证记录

## 契约对照

三个 Agent Schema、消息信封、人类决策 Schema 的字段名、枚举和 required 语义保持不变。

新增业务约束：

- `verdict=pass` 时，`coverage_matrix` 必须覆盖 `traceability_matrix` 中全部 `requirement_id`
- `verdict=fail` 时，每条 `return_items` 必须有非空 `reason` 和 `suggested_fix`

## 已实现 / 未实现

| 项 | 状态 |
|---|---|
| Mock 全链路 | 已实现 |
| 真实 fail / 升级路径 | 已验证 |
| 真实 pass 路径 | 已走通 `wf-real-pass-path-final-v2`：pass → approve → COMPLETED |
| 审查可见澄清结论 | 已实现 |
| 答非所问澄清拒绝 | 已实现 |
| 完整 raw_output Schema 回归 | 已实现 |
| 推理层覆盖与退回有效性检查 | 已实现 |
| 超时调度与审计 | 已实现，单测覆盖 |
| Redis/S3/Web/A2A/MCP | 未实现 |
| git tag `mvp-0.3-conditional` | 本次提交后打上 |
| git tag `mvp-0.3-real-hardening` | 未打，需完成 C++ 质量门禁后再打 |

## 验收命令

```bash
pytest tests/ -v
python -m orchestrator.run --doc examples/sample_doc.md --mock --auto-human
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human
```

## 已知风险

- 真实审查 Agent 对需求完整性要求很高，文档一旦重新堆入次要协议细节，仍可能连续 fail
- 需求审查仍可能给出 `partial` 和 major 细节问题，但不阻塞核心路径编写
- 真实 pass 仍存在用例事实错误漏检，例如 `TC-004` 密码长度标注与实际不符
- `--auto-human` 仍是关键词匹配，仅用于测试和演示
- 当前超时实现针对单进程同步调用
