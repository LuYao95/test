# S3 工件存储：完成标准与回滚检查点

日期：2026-12-29  
范围：按已收口授权，为工件存储增加可切换的 S3/对象存储 backend。默认仍使用本地文件；S3 仅通过配置开关启用。  
限定：不改状态机、消息信封、Agent Schema、审查 prompt、审查标准；不替换 SQLite 幂等/超时存储；不替换 `InMemoryBus`；不实施同一 `workflow_id` 内并行、生产级权限平台或生产监控平台；不执行生产发布。

不做：默认启用 S3；S3 不可用时静默回退本地；把凭据、`raw_output`、`llm_traces`、真实用户数据写入公开仓库或日志；替换 SQLite / `InMemoryBus`；同一 `workflow_id` 内并行；生产级权限平台；生产监控平台；生产发布执行；把本项写成存储替换全部完成、质量合格或真实 S3 已验证，除非真实 S3 已实际跑通。

开工前基线：`mvp-0.3.39-s3-artifact-store-authorization-close` / `508f961`  
功能回滚点：`mvp-0.3.38-s3-artifact-store-authorization` / `2271ff4`  
授权记录：`docs/s3-artifact-store-authorization.md` / `47831c6`  
发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`  
不打新的 `real-hardening` tag。

评审结论口径：

> S3 工件存储已在“仅替换工件存储、默认仍用本地文件、S3 通过配置开关启用、S3 不可用时明确报错不静默回退、不改 SQLite/InMemoryBus/状态机/Schema/审查标准”的限定范围内进入评审；是否通过，需以验收对照和实现证据为准。该结论不包含质量合格结论、生产发布执行、Redis 存储、同一 `workflow_id` 内并行或生产级权限/监控。本项通过不自动批准下一项开工。授权实施不等于已经实施；本验收标准提交时存储仍未替换。若未实际运行真实 S3，只能写 Fake/契约测试完成，不能写真实 S3 已验证。

## 完成标准

1. 本验收标准先提交，再改运行时。
2. 现有本地 `ArtifactStore` 行为保持默认，不回归。
3. 增加可切换 S3 backend；配置开关建议为 `MAS_ARTIFACT_STORE=local|s3`，默认 `local`。
4. S3 启用后可读写工件，并保持现有工件 `ref` / `version` 语义。
5. 旧本地工件在默认本地模式下仍可回读；新工件可写。
6. S3 bucket/prefix/region/endpoint 通过配置或环境变量提供。
7. S3 凭据不入库、不进日志、不进工件。
8. S3 不可用或配置缺失时明确报错，不静默回退本地。
9. 提供本地到 S3 的迁移或校验说明；不要求本项一次性迁移全部历史工件，但必须写清边界。
10. 默认 `pytest` 不依赖真实 S3；S3 契约测试可用 Fake/本地替身。
11. 真实 S3 集成测试默认跳过，只有显式开关才跑。
12. 默认测试不回归；新增测试后，原有默认套件仍全部通过，真实集成仍跳过。
13. 文档写明：本项不是质量合格结论，不是生产发布执行，也不是存储替换全部完成。
14. 记录文档不含 API Key、S3 凭据、`raw_output`、`llm_traces`。
15. 回滚方式：关闭 S3 开关，回到本地 artifacts。
16. 此后沟通稿不再入库。

## 已知限制

1. 授权实施不等于已经实施。
2. 未实际运行真实 S3 时，不能写成真实 S3 已验证。
3. 本项只替换工件存储，不等于 SQLite / `InMemoryBus` 已替换。
4. 核心 pass 路径本次仍是 `fail → resolve`，不能写成稳定 pass。
5. 受控真实集成进 CI 仍只是一次手动运行成功。
6. `--auto-human` / `ScriptedHumanGateway` 仅测试用。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.39-s3-artifact-store-authorization-close` / `508f961`。
2. 功能回滚仍可退到 `mvp-0.3.38-s3-artifact-store-authorization` / `2271ff4`。
3. 运行时回滚：关闭 S3 开关，回到本地 artifacts。
4. 旧 tag 不移动。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、S3 凭据、脱敏样本不入库。
6. 失败时停止替换存储、停止实施任何其他被解除项、停止执行生产发布。
7. 本验收标准提交前，不改运行时。
