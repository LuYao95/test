# 同一 workflow_id 内并行：完成标准与回滚检查点

日期：2026-12-29  
范围：按已收口授权，为同一 `workflow_id` 增加可切换的并行路径。默认仍串行；并行仅通过配置开关启用。  
限定：不动默认串行状态机路径；不动 `InMemoryBus`；不动 Schema/审查标准；不替换默认 SQLite / 本地 artifacts；不实施生产级权限平台或生产监控平台；不执行生产发布。

不做：默认启用同一 `workflow_id` 内并行；并行失败时静默回退串行；把凭据、`raw_output`、`llm_traces`、真实用户数据写入公开仓库或日志；替换 `InMemoryBus`；改 Schema/审查标准；生产级权限平台；生产监控平台；生产发布执行；把本项写成已经实施并行、质量合格、真实 Redis/S3 已验证或并发安全已具备。

开工前基线：`mvp-0.3.47-same-workflow-parallel-authorization-close` / `8fe0e91`  
功能回滚点：`mvp-0.3.46-same-workflow-parallel-authorization` / `3ef6151`  
授权记录：`docs/same-workflow-parallel-authorization.md` / `662a223`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
不打新的 `real-hardening` tag。

评审结论口径：

> 同一 `workflow_id` 内并行已在“默认仍串行、并行通过配置开关启用、失败时明确报错并升级不静默回退串行、不动默认串行路径/InMemoryBus/Schema/审查标准”的限定范围内进入评审；是否通过，需以验收对照和实现证据为准。该结论不包含质量合格结论、生产发布执行、生产级权限/监控，也不表示真实 Redis/S3 已验证或并发安全已具备。本项通过不自动批准下一项开工。授权实施不等于已经实施；本验收标准提交时同一 `workflow_id` 仍串行。实施前须先关闭真实 Redis/S3 验证，或由人类书面接受风险并记录。

## 完成标准

1. 本验收标准先提交，再改运行时。
2. 实施前须先完成真实 Redis / 真实 S3 验证，或落库人类书面风险接受。未完成前不得改运行时。
3. 现有同一 `workflow_id` 串行路径保持默认，不回归。
4. 增加可切换的同一 `workflow_id` 内并行路径；配置开关建议为 `MAS_WORKFLOW_PARALLEL=serial|parallel`，默认 `serial`。
5. 并行启用后，同一 `workflow_id` 内允许的并行步骤不得破坏消息幂等、超时登记和工件隔离。
6. 不同 `workflow_id` 的现有并行 runner 保持可用，且不得与本项互相污染。
7. 并行失败时明确报错并升级，不静默回退串行。
8. 显式走默认串行路径的测试和调用，不得被并行开关污染。
9. 默认 `pytest` 不依赖真实 Redis / 真实 S3；真实集成测试默认跳过。
10. 默认测试不回归；新增测试后，原有默认套件仍全部通过，真实 LLM / 真实 S3 / 真实 Redis 仍跳过。
11. 文档写明：本项不是质量合格结论，不是生产发布执行，也不是并发安全已具备。
12. 记录文档不含 API Key、Redis/S3 凭据、`raw_output`、`llm_traces`。
13. 回滚方式：关闭并行开关，回到同一 `workflow_id` 串行。
14. 此后沟通稿不再入库。

## 已知限制

1. 授权实施不等于已经实施。
2. 真实 Redis / 真实 S3 未验证时，不能写成真实 Redis/S3 已验证，也不能写成并发安全已具备。
3. 不同 `workflow_id` 并行已经存在，不等于同一 `workflow_id` 内并行已经实施。
4. 本项不动默认串行路径、`InMemoryBus`、Schema/审查标准。
5. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
6. 受控真实集成进 CI 仍只是一次手动运行成功。
7. `--auto-human` / `ScriptedHumanGateway` 仅测试用。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.47-same-workflow-parallel-authorization-close` / `8fe0e91`。
2. 功能回滚仍可退到 `mvp-0.3.46-same-workflow-parallel-authorization` / `3ef6151`。
3. 运行时回滚：关闭并行开关，回到同一 `workflow_id` 串行。
4. 旧 tag 不移动。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、Redis/S3 凭据、脱敏样本不入库。
6. 失败时停止实施同一 `workflow_id` 内并行、停止实施任何其他被解除项、停止执行生产发布。
7. 本验收标准提交前，不改运行时。
8. 真实 Redis/S3 验证或书面风险接受完成前，不改运行时。
