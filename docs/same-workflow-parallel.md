# 同一 workflow_id 内并行

本项按已收口授权，为同一 `workflow_id` 增加可切换的并行路径。默认仍串行。它不是质量合格结论，不是生产发布执行，也不是并发安全已具备。

## 开关

- 默认：`MAS_WORKFLOW_PARALLEL=serial`
- 启用并行：`MAS_WORKFLOW_PARALLEL=parallel`
- 显式传入 `workflow_parallel=serial` 时，即使环境变量为 `parallel`，仍走串行路径

依赖阶段仍按现有顺序执行：需求审查、澄清、用例编写、用例审查、最终验收。并行只作用于同一 `workflow_id` 内允许的独立步骤，例如工件写入与超时心跳。

## 失败策略

并行步骤失败时明确报错，不静默回退串行。非法开关值直接失败。

## 回滚

把 `MAS_WORKFLOW_PARALLEL` 改回 `serial`，或去掉该开关。

## 测试

默认 `pytest` 不依赖真实 Redis / 真实 S3。真实集成测试默认跳过。不同 `workflow_id` 的现有并行 runner 保持可用。

## 限制

1. 本项不是并发安全已具备。
2. 本机 Redis / 本机 S3 兼容服务回环验证，不等于生产 Redis / 生产 S3 已验证。
3. 默认串行路径、`InMemoryBus`、Schema、审查标准保持不变。
4. 默认存储仍是 SQLite / 本地 artifacts。
5. `.env`、凭据、`raw_output`、`llm_traces` 不入库。
