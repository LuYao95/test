# 可调度超时完成标准与回滚检查点

日期：2026-12-24  
范围：只做可调度超时。  
限定：当前 SQLite/本地 artifacts/InMemoryBus 不替换；不同 `workflow_id` 可并行；同一 `workflow_id` 内仍串行。

不做：Web/IM、Redis/S3、同一 `workflow_id` 内并行、删除 `main`。

开工前基线：`mvp-0.3.6-parallel-runtime` / `d8dc641`  
旧回滚点：`mvp-0.3.5-d1-runtime` / `1bcbf26`，`mvp-0.3.4-real-hardening` / `a7bd9a8` 不移动。  
不打新的 `real-hardening` tag。

## 完成标准

1. 超时登记持久化，键为 `workflow_id + state`。
2. 超时策略可配置，继续使用 `state_timeout_seconds` 和 `timeout_retries`。
3. worker 进入运行态后登记并刷新心跳。
4. 超时先重试 1 次，再升级人工。
5. 超时触发后写审计，workflow 状态可收口。
6. 进程重启后能从持久化登记恢复未完成超时。
7. 并行 runner 下不同 `workflow_id` 的超时互不污染。
8. 同一 `workflow_id` 内仍串行。
9. 超时后 `workflow_id` 仍不可复用；幂等键语义保持。
10. 不替换 SQLite、本地 artifacts、`InMemoryBus`。
11. `--auto-human` 仍仅用于测试。真实集成测试继续手动，不默认进 CI。
12. `pytest tests/ -v` 通过。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.6-parallel-runtime` / `d8dc641`。
2. 旧 tag 不移动。
3. 不 force push `main`，不删除 `main`。
4. 本地 sqlite 不入库，必要时删除后重建。
5. 失败时停止扩展 Web/IM、存储替换、同一 workflow 内并行。
