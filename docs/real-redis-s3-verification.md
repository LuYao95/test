# 真实 Redis / 真实 S3 验证记录

日期：2026-12-29  
范围：为同一 `workflow_id` 内并行实施项关闭前置验证。只记录本机真实 Redis 与本机 S3 兼容服务的集成测试结果。不改运行时，不实施同一 `workflow_id` 内并行，不替换默认 SQLite / 本地 artifacts，不执行生产发布。

绑定验收标准：`docs/same-workflow-parallel-acceptance.md` / `3adfdba`  
开工前基线：`mvp-0.3.47-same-workflow-parallel-authorization-close` / `8fe0e91`  
当前 `HEAD` / `origin/master`：`3adfdba`

## 结论口径

> 本机真实 Redis 与本机 S3 兼容服务的集成测试已跑通。该结论只覆盖本机回环验证，不包含生产 Redis / 生产 S3 已验证，不包含并发安全已具备，不包含同一 `workflow_id` 内并行已经实施，也不包含质量合格或生产发布执行。默认运行时仍是 SQLite / 本地 artifacts / `InMemoryBus`。同一 `workflow_id` 仍串行。

## 本机服务

| 项 | 结果 |
|---|---|
| Redis | 本机 `127.0.0.1:6379`，`redis-cli ping` 返回 `PONG`，版本 `8.12.2` |
| Python Redis 客户端 | `redis 5.2.1` |
| S3 兼容服务 | 本机 `127.0.0.1:9000`，Silo `RELEASE.2026-12-26T00-00-00Z` |
| Python S3 客户端 | `boto3 1.42.97` |
| 测试 bucket | 已创建；文档不记录凭据 |

说明：官方最新 MinIO 发行包为需许可证的 AIStor，无许可证时拒绝全部 S3 操作，因此本机验证改用社区维护的 S3 兼容服务 Silo。这不等于生产 S3 已验证。

## 真实验证命令与结果

真实 Redis：

```text
MAS_RUN_REDIS_INTEGRATION=1
MAS_RUNTIME_STORE=redis
pytest tests/test_redis_store.py::test_real_redis_round_trip -v -rs
```

结果：`1 passed, 1 warning`

真实 S3：

```text
MAS_RUN_S3_INTEGRATION=1
MAS_ARTIFACT_STORE=s3
pytest tests/test_s3_artifact_store.py::test_real_s3_round_trip -v -rs
```

结果：`1 passed, 2 warnings`

默认套件：

```text
pytest tests/ -v -rs
```

结果：`125 passed, 7 skipped, 1 warning`。真实 LLM / 真实 Redis / 真实 S3 仍默认跳过。

## 已知限制

1. 本记录只证明本机 Redis 与本机 S3 兼容服务可完成现有集成测试的读写往返。
2. 不能写成生产 Redis 已验证、生产 S3 已验证、并发安全已具备。
3. 不能写成同一 `workflow_id` 内并行已经实施。
4. 默认开关仍是 `MAS_RUNTIME_STORE=sqlite`、`MAS_ARTIFACT_STORE=local`。
5. `.env`、凭据、`raw_output`、`llm_traces` 不入库。
6. 本记录提交前，运行时仍未改；同一 `workflow_id` 仍串行。
7. 此后沟通稿不再入库。
