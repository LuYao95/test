# S3 工件存储

本项按已收口授权，为工件存储增加可切换的 S3 backend。默认仍使用本地文件。它不是 SQLite / `InMemoryBus` 替换，不是生产监控，也不是生产发布执行。

## 开关

- 默认：`MAS_ARTIFACT_STORE=local`
- 启用 S3：`MAS_ARTIFACT_STORE=s3`
- S3 需要：`MAS_S3_BUCKET`
- 可选：`MAS_S3_PREFIX`、`MAS_S3_REGION`、`MAS_S3_ENDPOINT`
- 凭据使用标准 AWS 环境变量，不入库、不进日志

测试或显式传入本地 `artifacts_root` 时，仍使用本地文件存储。

## 失败策略

S3 配置缺失或 backend 不可用时直接报错，不静默回退本地。

## 迁移与校验

本项不一次性迁移全部历史工件。若要把本地工件复制到 S3：

1. 保持默认本地模式，确认旧工件可读。
2. 配置 S3 后，按 `artifacts/{workflow_id}/...` 逐个上传。
3. 对每个对象回读，并核对其内容 hash。
4. 校验完成前，不要把默认开关切到 S3。

回滚：把 `MAS_ARTIFACT_STORE` 改回 `local`。

## 测试

默认 `pytest` 不依赖真实 S3。S3 契约测试使用 Fake client。真实 S3 集成默认跳过，只有设置 `MAS_RUN_S3_INTEGRATION=1` 才跑。

未实际运行真实 S3 时，只能写 Fake/契约测试完成，不能写真实 S3 已验证。

## 限制

1. 本项只替换工件存储，不替换 SQLite 幂等/超时存储，也不替换 `InMemoryBus`。
2. 只读统计报表仍按本地 artifacts 目录读取。
3. `.env`、`artifacts/`、`logs/`、S3 凭据、完整 `raw_output` 继续不入库。
4. 本项不是质量合格结论，也不是生产发布执行。
