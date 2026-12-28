# 受控真实集成进 CI

本项按已收口授权，增加受控真实 LLM 集成 CI。它不是默认 PR 门禁，不是生产监控，也不是生产发布执行。

## 触发方式

workflow：`.github/workflows/controlled-real-llm-integration.yml`

- 允许：`workflow_dispatch` 手动触发
- 允许：定时触发，cron `0 18 * * *`
- 不允许：`pull_request`、`push`、`pull_request_target`

失败只告警，不阻塞合并。`continue-on-error: true`。

## 运行范围

只跑 `tests/test_real_llm_integration.py`，覆盖：

- 缺配置不回退 Mock
- 澄清闭环：`examples/sample_doc.md`
- 核心 pass 路径：`examples/sample_doc_pass.md`
- 宽文档负向路径：`examples/sample_doc_wide.md`

默认本地 `pytest tests/ -v` 仍跳过真实集成。只有显式 `MAS_RUN_INTEGRATION=1` 或本受控 workflow 才跑。

## 密钥与脱敏

GitHub Secrets：

- `MAS_LLM_API_KEY`
- `MAS_LLM_BASE_URL`
- `MAS_LLM_MODEL_REQUIREMENT_REVIEWER`
- `MAS_LLM_MODEL_TEST_CASE_WRITER`
- `MAS_LLM_MODEL_TEST_CASE_REVIEWER`

CI 中 `MAS_LLM_TRACE_RAW_OUTPUT=false`。只上传 `logs/controlled_ci/*.json` 脱敏摘要。摘要不含 API Key、`raw_output`、`llm_traces`。

`.env`、`artifacts/`、`logs/`、完整 `raw_output` 继续不入库。

缺配置时测试直接失败，不会回退 Mock。

## 限制

1. 真实模型输出不稳定，单次 CI 结果不能写成质量合格或长期稳定。
2. 核心 pass 路径不强制 `verdict=pass`。
3. 宽文档路径允许 fail 后修订或升级。
4. 漏检默认不可判定。
5. `--auto-human` / `ScriptedHumanGateway` 仅测试用。
6. 本项不执行生产发布，也不实施 Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产级权限平台或生产监控平台。
