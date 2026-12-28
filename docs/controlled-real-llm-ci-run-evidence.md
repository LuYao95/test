# 受控真实集成进 CI：GitHub 手动运行证据

日期：2026-12-28  
范围：记录一次受控真实 LLM 集成 CI 的手动运行结果。只保留脱敏证据，不改运行时，不改审查标准，不执行生产发布。

记录绑定提交：`62e8323927054d44109f86fe8f65de35c4f940d0`  
阶段基线：`mvp-0.3.32-controlled-real-llm-ci` / `a576127`  
workflow：`.github/workflows/controlled-real-llm-integration.yml`

## 运行摘要

| 项 | 结果 |
|---|---|
| 运行编号 | `controlled-real-llm-integration #1` |
| run id | `52279118142` |
| 触发方式 | 手动 `workflow_dispatch` |
| 触发人 | `LuYao95` |
| 分支 | `master` |
| head_sha | `62e8323927054d44109f86fe8f65de35c4f940d0` |
| 状态 | Success |
| 总耗时 | 3 分 58 秒 |
| 真实集成测试 | `4 passed in 209.06s` |
| 上传工件 | `controlled-real-llm-summaries`，1534 bytes |
| artifact id | `18044430914` |
| artifact digest | `sha256:c832022c84d50b76b9a7aff115d69eb64d84d959059b63ced07aaf1397170df6` |
| Artifacts 数量 | 1 |

公开页面：

- workflow 列表：`https://github.com/LuYao95/test/actions/workflows/controlled-real-llm-integration.yml`
- 本次运行：`https://github.com/LuYao95/test/actions/runs/52279118142`

## 测试结果

`Run controlled real LLM integration tests` 步骤日志显示：

- `tests/test_real_llm_integration.py::test_real_llm_missing_config_does_not_fallback_to_mock` PASSED
- `tests/test_real_llm_integration.py::test_real_llm_clarification_closed_loop` PASSED
- `tests/test_real_llm_integration.py::test_real_llm_core_pass_closed_loop` PASSED
- `tests/test_real_llm_integration.py::test_real_llm_wide_doc_fail_or_escalate_closed_loop` PASSED

```text
4 passed in 209.06s (0:03:29)
```

该步骤日志截图未见 API Key、`raw_output`、`llm_traces`。

## 失败处理与合并门禁

- 本次运行成功
- workflow 仍配置 `continue-on-error: true`
- 该 workflow 不响应 `pull_request`、`push`、`pull_request_target`
- 失败只告警，不阻塞合并
- 本次成功不代表合并门禁已覆盖真实闭环

## 工件与脱敏

总览页 Artifacts 区域显示：

- 仅 1 个工件
- 名称：`controlled-real-llm-summaries`
- artifact id：`18044430914`
- 大小：1534 bytes
- digest：`sha256:c832022c84d50b76b9a7aff115d69eb64d84d959059b63ced07aaf1397170df6`
- 产生于 runtime

workflow 只上传 `logs/controlled_ci/*.json`。公开 API 可核对工件元数据。本记录落库时尚未逐文件打开摘要内容；后续已完成内容核验，见 `docs/controlled-real-llm-ci-artifact-verification.md`，提交 `b96c57a`。

核验结果：

- zip SHA256 与 GitHub digest 一致
- 解压仅 3 个脱敏 JSON：`wf-real-clarify-summary.json`、`wf-real-pass-summary.json`、`wf-real-wide-summary.json`
- 未出现 `raw_output`、`llm_traces`、`MAS_LLM_API_KEY`、`api_key`、`sk-`、`Bearer`
- 本次样本：澄清闭环 `pass` + `approve`；核心 pass 路径 `fail → resolve`；宽文档路径 `fail → resolve`
- 该核验只关闭“摘要包未逐文件打开”这一事实限制，不能写成默认 CI 已覆盖真实闭环、真实 LLM 已稳定验证或核心 pass 路径已稳定 pass

`.env`、API Key、`raw_output`、`llm_traces`、真实用户数据不入库。

## 默认测试

本地默认 `pytest tests/ -v -rs`：

```text
109 passed, 5 skipped, 1 warning
```

5 个 skipped 仍是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 已知限制

1. 这是一次手动运行成功，不能外推为长期稳定。
2. 核心 pass 路径测试不强制 `verdict=pass`。
3. 宽文档路径允许 fail 后修订或升级。
4. 漏检默认不可判定。
5. `--auto-human` / `ScriptedHumanGateway` 仅测试用。
6. 运行日志有 GitHub 警告：`upload-artifact@v4` 仍使用 Node.js 20，将被弃用。该警告不影响本次测试通过。
7. 摘要工件内容核验已完成；关闭的只是“摘要包未逐文件打开”这一事实限制。
8. 核心 pass 路径本次是 `fail → resolve`，不能写成稳定 pass。
9. 生产发布批准保留，但暂不执行。

## 不能写成

- 默认 CI 已覆盖真实闭环
- 真实集成已进入每次 PR 的 CI
- 真实 LLM 已稳定验证
- 质量合格
- 风险已消除
- 已经执行生产发布
- 核心 pass 路径已稳定 pass
- 已经实施 Redis/S3、同一 workflow 内并行、删除 main、生产级权限平台或生产监控平台
