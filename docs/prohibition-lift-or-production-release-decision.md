# 禁止项解除或生产发布人工决策记录

日期：2026-12-28  
范围：只读记录人类是否解除某一项禁止、是否批准生产发布、范围、回滚点和仍禁止事项。不改运行时，不改审查标准，不新增真实 LLM 调用，不实施任何禁止项。

记录绑定提交：`6bb97c94ab1207974553b91f916364307d7b8d89`  
开工基线：`mvp-0.3.25-version-freeze-release-decision-close` / `c1c9f00`  
`6bb97c9` 相对 `c1c9f00` 只新增验收标准文档，运行时未变。

决定人：当前用户  
决定时间：2026-12-28  
决定方式：逐项明确选择。本次决定不由 `--auto-human` / `ScriptedHumanGateway` 代填。

## 人工决定

> 继续不批准生产发布。全部禁止项继续禁止。本项不实施任何禁止项。

该决定不等于生产发布批准，不等于质量合格，也不等于风险已消除。

## 逐项决定

| 事项 | 决定 |
|---|---|
| 生产发布 | 继续不批准生产发布 |
| Redis/S3 / 存储替换 | 继续禁止 |
| 同一 `workflow_id` 内并行 | 继续禁止 |
| 删除 `main` | 继续禁止 |
| 默认真实集成进 CI | 继续禁止 |
| 生产级多租户权限平台 | 继续禁止 |
| 生产监控平台 | 继续禁止 |

没有任何一项被解除。本项没有实施 Redis/S3、同一 `workflow_id` 内并行、删除 `main`、默认真实集成进 CI、生产级权限平台或生产监控平台。

## 范围与基线

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.24-version-freeze-release-decision` / `c04f9a5`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 既有人工发布决策继续有效：进入发布候选，但不批准生产发布
- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`
- 默认 CI：不跑真实集成

## 回滚点

- 本项回滚：`mvp-0.3.25-version-freeze-release-decision-close` / `c1c9f00`
- 功能回滚：`mvp-0.3.24-version-freeze-release-decision` / `c04f9a5`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 旧 tag 不移动
- 不 force push `main`，不删除 `main`

## 已知限制继续保留

- R1–R9 仍作为发布前已知限制保留
- 进入发布候选不等于生产发布批准
- 风险接受不等于风险消失
- 记录“继续禁止”不等于禁止项已实施

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 不能写成

- 已批准生产发布
- 已解除任何禁止项
- 已实施 Redis/S3、同一 workflow 内并行、删除 main、默认真实集成进 CI、生产级权限平台或生产监控平台
- 质量合格
- 风险已消除
- 可以发布为生产质量结论
