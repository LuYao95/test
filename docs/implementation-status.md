# 实现现状

记录日期：2026-12-23

## 当前阶段

阶段 B 已完成真实 LLM PoC，阶段 C 已补上超时调度、幂等持久化确认和审计回溯。默认仍走 Mock；配置 `.env` 后可用 `--real-llm`。

## 文件树与职责

- `agents/*/prompt.txt`、`schema.json`：三角色契约，字段语义未改
- `agents/*/client.py`：真实 LLM 调用封装
- `llm/gateway.py`：统一网关，结构化输出、重试、trace
- `llm/config.py`：读取 `.env` 与 `MAS_LLM_*` 环境变量
- `orchestrator/`：状态机、路由、Schema 校验、幂等、审计、超时调度
- `schemas/`：消息信封、人类决策、工件引用
- `tests/`：Mock 闭环、Schema 拒绝、修订上限、LLM 契约、超时、幂等、审计
- `docs/`：确认答复与实现现状

## 契约对照

三个 Agent Schema、消息信封、人类决策 Schema 的字段名、枚举和 required 语义保持 M0 版本。

编排器仍只读：

- `overall_status`
- `generation_status`
- `verdict`
- 人类 `decision`

为修复真实运行中的澄清死循环，状态机增加了澄清轮次上限，以及 Agent 超时/非法输出后的升级路径。路由仍只看封闭决策字段。

## 已实现 / 未实现 / 占位

| 项 | 状态 |
|---|---|
| Mock 全链路 | 已实现 |
| `--real-llm` 与 LLM 网关 | 已实现，真实运行 `wf-real-llm-poc2` 已到 `COMPLETED` |
| Schema 校验、幂等、审计 | 已实现 |
| 超时调度 | 已实现：RUNNING 状态超时重试一次，再失败升级 |
| SQLite 幂等重启后仍有效 | 已用测试确认 |
| 按 `workflow_id` 回溯消息、状态转换、人类决策 | 已实现 |
| 真实 API 集成测试 | 默认跳过，需 `MAS_RUN_INTEGRATION=1` |
| Redis/S3/Web/A2A/MCP | 未实现 |
| git tag `mvp-0.1` / `mvp-0.2-llm-poc` | 未打，需明确要求后再提交 |

## 验收命令

```bash
pytest tests/ -v
python -m orchestrator.run --doc examples/sample_doc.md --mock --auto-human
python -m orchestrator.run --doc examples/sample_doc.md --real-llm --auto-human
```

## 已知风险

- 真实模型可能不支持 `json_schema`，网关会回退到 `json_object`，但仍做本地严格校验
- 真实审查可能连续失败并升级人工，这是门禁生效，不是流程中断
- 当前超时实现针对单进程同步调用；分布式调度仍属后续阶段
