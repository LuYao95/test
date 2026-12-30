# 产品文档审查与测试用例生成多智能体协作系统

当前已完成阶段 B 真实 LLM PoC，并补上阶段 C 的超时、幂等持久化和审计回溯。默认仍走 Mock；配置 `.env` 后可用 `--real-llm`。

## 仓库与基线

- 公开仓库：`https://github.com/LuYao95/test`
- 当前开发分支：`master`
- GitHub 默认分支是 `master`。远程 `main` 已删除；如需恢复，用删除前 commit `cb447e967e7e187c39bbc1a6b0aec799a9f7c4f2` 重建。不要把 `main` 当作当前代码入口。
- 当前阶段基线 tag：`mvp-0.3.50-same-workflow-parallel`，指向 `0ee0e44`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 本项回滚点：`mvp-0.3.47-same-workflow-parallel-authorization-close` / `8fe0e91`
- 功能回滚点：`mvp-0.3.46-same-workflow-parallel-authorization` / `3ef6151`
- 更早回滚点：`mvp-0.3.49-real-redis-s3-verification-close` / `001f169`，`mvp-0.3.48-real-redis-s3-verification` / `9d5aeb1`，`mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`，`mvp-0.3.43-redis-idempotency-timeout-store-authorization-close` / `bd7a670`，`mvp-0.3.41-s3-artifact-store-close` / `95b0021`，`mvp-0.3.39-s3-artifact-store-authorization-close` / `508f961`，`mvp-0.3.37-delete-main-close` / `327eb44`，`mvp-0.3.35-delete-main-authorization-close` / `62adf7b`，`mvp-0.3.33-controlled-real-llm-ci-close` / `3c9a370`，`mvp-0.3.31-implementation-order-production-release-authorization-close` / `aefa1a8`，`mvp-0.3.29-second-prohibition-lift-production-release-decision-close` / `194430f`，`mvp-0.3.27-prohibition-lift-production-release-decision-close` / `7859580`，`mvp-0.3.25-version-freeze-release-decision-close` / `c1c9f00`，`mvp-0.3.23-pre-release-human-risk-acceptance-close` / `81d62b9`，`mvp-0.3.21-real-llm-stability-risk-list-close` / `6c46e6b`，`mvp-0.3.19-clarification-loop-stability-close` / `f5c7a63`，`mvp-0.3.17-wide-doc-negative-sampling-close` / `cc80307`，`mvp-0.3.15-core-pass-stability-close` / `fea019d`，`mvp-0.3.13-real-llm-integration-close` / `ab75393`，`mvp-0.3.9-audit-reporting-close` / `81ec7d8`，`mvp-0.3.7-timeout-baseline` / `888d158`，`mvp-0.3.6-parallel-runtime` / `d8dc641`，`mvp-0.3.5-d1-runtime` / `1bcbf26`，`mvp-0.3.4-real-hardening` / `a7bd9a8`
- 不要把 `.env`、`artifacts/`、`logs/`、完整 `raw_output` 提交进仓库

## 角色

- `requirement_reviewer`：审查产品文档，输出 `overall_status`
- `test_case_writer`：编写测试用例，输出 `generation_status`
- `test_case_reviewer`：审查用例，输出 `verdict`
- 编排器：只读上述封闭字段做路由，Agent 之间不直连

人类只介入阻塞澄清、最终验收和异常裁决。

## 环境

- Python 3.9+（规格建议 3.11+；当前环境可用 3.9）
- 依赖见 `requirements.txt`

```bash
python -m pip install -r requirements.txt
```

真实 LLM 需要配置。可复制 `config/llm.env.example` 为项目根目录 `.env`，程序启动时会自动读取。不要把 API Key 写进仓库或日志。工件存储默认仍是本地 `artifacts/`；只有显式 `MAS_ARTIFACT_STORE=s3` 才启用 S3，说明见 `docs/s3-artifact-store.md`。幂等/超时存储默认仍是 SQLite；只有显式 `MAS_RUNTIME_STORE=redis` 才启用 Redis，说明见 `docs/redis-idempotency-timeout-store.md`。同一 `workflow_id` 默认仍串行；只有显式 `MAS_WORKFLOW_PARALLEL=parallel` 才启用同一工作流内并行，说明见 `docs/same-workflow-parallel.md`。

## 运行

Mock 交互式人类门禁：

```bash
python -m orchestrator.run --doc examples/sample_doc.md --mock
```

Mock 无人值守：

```bash
python -m orchestrator.run --doc examples/sample_doc.md --mock --auto-human
```

真实 LLM：

```bash
python -m orchestrator.run --doc examples/sample_doc.md --real-llm
```

按 `workflow_id` 只读查看审计统计：

```bash
python -m orchestrator.report --workflow-id wf-xxxx
python -m orchestrator.report --all
```

统计口径与限制见 `docs/audit-reporting.md`。该报表不是生产监控平台。

人类门禁队列适配层：

```bash
python -m orchestrator.run --doc examples/sample_doc.md --mock --human-queue
set MAS_HUMAN_TOKEN=replace-me
python -m orchestrator.human_api list
```

说明见 `docs/web-im-human-queue.md`。这不是生产级权限平台。

`--real-llm` 缺少必要环境变量时会直接报错，不会静默回退到 Mock。模型输出必须通过现有 Schema；失败会重试一次，再失败进入人工升级。
`--auto-human` 仅用于测试和演示。真实使用时应人工回答澄清问题；答非所问的澄清会被拒绝，不会进入用例编写。自动澄清优先按 `issue_id` 映射固定回答，匹配不到时再按问题关键词回答。

## 测试

```bash
pytest tests/ -v
```

默认不跑真实 API。集成测试带 `@pytest.mark.integration`，只有设置 `MAS_RUN_INTEGRATION=1` 才会执行。真实闭环覆盖澄清、核心 pass 和宽文档路径，说明见 `docs/real-llm-integration.md`。受控 CI 只允许手动或定时触发，不默认每次 PR 跑，说明见 `docs/controlled-real-llm-ci.md`。需要真实凭据时：

```bash
set MAS_RUN_INTEGRATION=1
pytest tests/test_real_llm_integration.py -v
```

Agent 在 `REQ_REVIEW_RUNNING` / `CASE_GEN_RUNNING` / `CASE_REVIEW_RUNNING` 超时后会重试一次，再失败升级人工。

Mock 主路径：`blocked → 澄清 → 编写 → 审查 fail → 修订 → 审查 pass → 最终验收`。

## 目录

- `agents/*/prompt.txt`、`schema.json`、`client.py`：角色契约与真实调用封装
- `llm/`：LLM 网关、配置、Fake/OpenAI 兼容客户端
- `schemas/`：消息信封、人类决策、工件引用
- `orchestrator/`：状态机、校验、工件、审计、幂等、超时调度、只读统计报表
- `artifacts/{workflow_id}/`：不可变工件；默认本地文件，S3 需显式开启
- `artifacts/{workflow_id}/llm_traces/`：真实/Fake LLM 调用追踪
- `logs/audit.jsonl`：审计日志
