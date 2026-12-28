# 受控真实集成进 CI：完成标准与回滚检查点

日期：2026-12-28  
范围：按已收口授权，增加受控真实 LLM 集成 CI。仅允许手动触发或定时触发；不默认每次 PR 触发；只跑核心 pass、宽文档负向、澄清闭环三条路径；失败只告警，不阻塞合并。  
限定：不改状态机、消息信封、Agent Schema、审查 prompt、审查标准；当前 SQLite/本地 artifacts/InMemoryBus 不替换；不删除 `main`；不执行生产发布。

不做：默认每次 PR 跑真实集成；把真实集成并入默认 `pytest`；上传或提交 API Key、`raw_output`、`llm_traces`、真实用户数据；Redis/S3；同一 `workflow_id` 内并行；生产级权限平台；生产监控平台；生产发布执行；把单次 CI 结果写成质量合格或稳定验证。

开工前基线：`mvp-0.3.31-implementation-order-production-release-authorization-close` / `aefa1a8`  
功能回滚点：`mvp-0.3.30-implementation-order-production-release-authorization` / `e292938`  
授权记录中的实施回滚点：`mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
不打新的 `real-hardening` tag。

评审结论口径：

> 受控真实集成进 CI 已在“仅手动或定时触发、不默认每次 PR、只跑三条路径、失败只告警、密钥不入库、默认 pytest 仍跳过真实集成、不改状态机/Schema/审查标准”的限定范围内进入评审；是否通过，需以验收对照和实现证据为准。该结论不包含质量合格结论、生产发布执行、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。

## 完成标准

1. 新增受控 CI workflow，只包含 `workflow_dispatch` 和定时触发。
2. workflow 不含 `pull_request`、`push`、`pull_request_target`。
3. 只跑三条真实路径：核心 pass、宽文档负向、澄清闭环；可包含缺配置不回退 Mock 的检查。
4. 失败只告警，不阻塞合并。
5. API Key 只从 GitHub Secrets 注入，不写入仓库、日志或摘要。
6. `raw_output`、`llm_traces`、真实用户数据不入公开仓库，也不作为 CI 工件上传。
7. 默认 `pytest` 仍跳过真实集成；只有显式 `MAS_RUN_INTEGRATION=1` 才跑。
8. 缺配置时清晰报错，不回退 Mock。
9. 默认测试不回归；新增契约测试后，默认套件仍全部通过，真实集成仍跳过。
10. 文档写明：本项不是质量合格结论，不是生产发布执行，也不是生产监控。
11. 记录文档和 CI 摘要不含 API Key、`raw_output`、`llm_traces`。
12. 此后沟通稿不再入库。

## 已知限制

1. 真实模型输出不稳定，单次 CI 结果不能外推为长期稳定。
2. 核心 pass 路径不强制 `verdict=pass`。
3. 宽文档路径允许 fail 后修订或升级。
4. 漏检没有独立金标准。
5. `--auto-human` / `ScriptedHumanGateway` 仅测试用。
6. 本项失败只告警，不代表合并门禁已覆盖真实闭环。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.31-implementation-order-production-release-authorization-close` / `aefa1a8`。
2. 功能回滚仍可退到 `mvp-0.3.30-implementation-order-production-release-authorization` / `e292938`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 失败时停止扩展默认真集成进 PR CI、Redis/S3、同一 workflow 内并行和生产发布执行。
