# 真实 LLM 端到端集成测试与受控手动门禁

本项只补真实三 Agent 闭环的受控测试，不改状态机、消息信封或 Agent Schema。默认 `pytest` 不跑真实 API。

## 运行

默认：

```bash
pytest tests/ -v
```

显式打开真实集成：

```bash
set MAS_RUN_INTEGRATION=1
pytest tests/test_real_llm_integration.py -v
```

需要已配置 `.env` 中的 `MAS_LLM_*`。缺少环境变量时直接失败，不会回退 Mock。

## 覆盖路径

- `examples/sample_doc.md`：澄清闭环
- `examples/sample_doc_pass.md`：核心文档闭环。测试断言到达 `COMPLETED`，不强制 `verdict=pass`
- `examples/sample_doc_wide.md`：宽文档负向 fail/升级路径

人类门禁使用测试专用 `ScriptedHumanGateway`。`--auto-human` 仍仅用于测试。

## 脱敏

测试只写脱敏摘要：`workflow_id`、最终状态、`verdict`、`human_decision`、`revision_attempt`、误 pass/漏检标记。摘要不含 API Key、`raw_output`、完整 `llm_traces`。

`artifacts/`、`logs/`、`.env`、完整 `raw_output` 继续不入库。

## 限制

1. 真实模型输出不稳定，单次通过不能写成质量合格。
2. 核心文档路径本次真实运行最终 `verdict=fail` 后人工 `resolve`，只验证了升级闭环，未验证稳定 pass。
3. 宽文档路径允许 fail 后修订或升级。
4. 漏检默认不可判定。
5. 本项不默认进入每次 PR 的 CI，也不是生产监控。受控手动或定时真实集成见 `docs/controlled-real-llm-ci.md`。
