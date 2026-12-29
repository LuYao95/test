# 同一 workflow_id 内并行实施授权记录：完成标准与回滚检查点

日期：2026-12-29  
范围：只读记录人类对“同一 `workflow_id` 内并行”实施项的逐项授权。  
限定：不改运行时、不改审查标准、不新增外部依赖；当前默认 SQLite / 本地 artifacts / `InMemoryBus` 不替换；本项不改 CI，不实施同一 `workflow_id` 内并行，不替换 `InMemoryBus`，不实施生产级权限平台或生产监控平台，不执行生产发布。

不做：代替人类填写授权；直接实现同一 `workflow_id` 内并行；改状态机默认串行路径；替换 `InMemoryBus`；实施生产级权限平台或生产监控平台；执行生产发布；把授权记录写成已经实施并行；把风险接受写成质量合格；新增真实 LLM 补样；修改状态机、消息信封、Agent Schema、审查 prompt、审查标准。

开工前基线：`mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`  
功能回滚点：`mvp-0.3.44-redis-idempotency-timeout-store` / `815aef7`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
更早回滚点：`mvp-0.3.43-redis-idempotency-timeout-store-authorization-close` / `bd7a670` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 同一 `workflow_id` 内并行实施授权记录已在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前默认 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和人工授权记录为准。该结论不包含功能改造、CI 改造、质量合格结论、生产发布执行、已经实施同一 `workflow_id` 内并行或生产级权限/监控。本项通过不自动批准下一项开工。即使授权了同一 `workflow_id` 内并行，也不等于已经实施。

## 完成标准

1. 记录人类是否授权进入“同一 `workflow_id` 内并行”实施授权记录。不得由实现侧代填。
2. 记录实施范围：是否仅允许同一 `workflow_id` 内并行、是否保持默认同 `workflow_id` 串行、是否通过配置开关启用。不得由实现侧代填。
3. 记录明确不做：是否不动默认串行状态机路径、是否不动 `InMemoryBus`、是否不动 Schema/审查标准。不得由实现侧代填。
4. 记录失败策略：同一 `workflow_id` 内并行失败时是明确报错并升级，还是允许静默回退串行。不得由实现侧代填。
5. 记录回滚方式：关闭并行开关，回到同一 `workflow_id` 串行。不得由实现侧代填。
6. 记录责任人、验收标准路径，以及其他已解除项是否继续暂不实施。不得由实现侧代填。
7. 记录是否允许执行生产发布。不得由实现侧代填。
8. 若人类未给出逐项授权，本项不得收口。
9. 即使记录了授权，本项也不实施同一 `workflow_id` 内并行，也不执行生产发布。真正实施须另开实施项，并先提交该实施项验收标准。
10. 必须原样记录人类逐项决定，不得改写成 DeepSeek 建议稿。
11. 不能写成质量合格、风险已消除、已经实施并行或已经执行生产发布。
12. 不改运行时代码，不改 CI，不新增真实 LLM 调用。
13. 默认 `pytest` 仍为 `125 passed, 7 skipped` 不回归。
14. 记录文档不含 API Key、Redis/S3 凭据、`raw_output`、`llm_traces`。
15. 文档写明：本项只做授权记录，不是功能改造，也不自动实施同一 `workflow_id` 内并行。
16. 此后沟通稿不再入库。

## 已知限制

1. 授权实施同一 `workflow_id` 内并行不等于已经实施。
2. 批准生产发布不等于已经执行生产发布。
3. 风险接受不等于风险消失。
4. `--auto-human` / `ScriptedHumanGateway` 不能代替本次人工授权。
5. 漏检没有独立金标准。
6. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
7. 受控真实集成进 CI 仍只是一次手动运行成功。
8. S3 工件存储 Fake/契约测试完成，未在真实 S3 验证。
9. Redis 幂等/超时存储 Fake/契约测试完成，未在真实 Redis 验证。
10. 不同 `workflow_id` 并行已经存在，不等于同一 `workflow_id` 内并行已经实施。
11. 只读统计报表仍按本地 artifacts 目录读取。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.45-redis-idempotency-timeout-store-close` / `27fbc33`。
2. 功能回滚仍可退到 `mvp-0.3.44-redis-idempotency-timeout-store` / `815aef7`。
3. 旧 tag 不移动。
4. `.env`、artifacts、logs、`raw_output`、`llm_traces`、Redis/S3 凭据、脱敏样本不入库。
5. 本项失败时停止实施同一 `workflow_id` 内并行、停止实施任何其他被解除项、停止执行生产发布。
6. 人类未完成逐项授权前，不写授权记录，不打本项收口 tag。
