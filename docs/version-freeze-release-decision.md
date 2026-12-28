# 版本冻结与发布决策记录

日期：2026-12-28  
范围：只读记录人类发布决策、发布范围、已知限制、回滚点和仍禁止事项。不改运行时，不改审查标准，不新增真实 LLM 调用。

记录绑定提交：`43dcb59faa4daf69a18f8de0cb17740df5fe9008`  
开工基线：`mvp-0.3.23-pre-release-human-risk-acceptance-close` / `81d62b9`  
`43dcb59` 相对 `81d62b9` 只新增验收标准文档，运行时未变。

决定人：当前用户  
决定时间：2026-12-28  
决定方式：逐项明确选择。本次决定不由 `--auto-human` / `ScriptedHumanGateway` 代填。

## 人工发布决策

> 进入发布候选，但不批准生产发布。

该决定不等于生产发布批准，不等于质量合格，也不等于风险已消除。

## 发布范围

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`
- 默认 CI：不跑真实集成
- 人类门禁：真实使用应人工回答；`--auto-human` / `ScriptedHumanGateway` 仅测试用

## 已知限制 R1–R9

人工已接受以下限制，作为发布前已知限制保留：

| 编号 | 风险 | 决定 |
|---|---|---|
| R1 | 真实模型输出不稳定 | 接受 |
| R2 | 宽文档误 pass：本次未出现，但不能外推为以后不会误 pass | 接受 |
| R3 | 漏检不可判定 | 接受 |
| R4 | 首轮编写质量波动 | 接受 |
| R5 | 澄清后仍可能无法 pass | 接受 |
| R6 | 脚本化人类门禁仅测试用 | 接受 |
| R7 | 默认 CI 未覆盖真实闭环 | 接受 |
| R8 | 需求审查口径波动 | 接受 |
| R9 | 编写事实错误由现有门禁拦截后升级 | 接受 |

既有人工验收结论继续有效：

> 接受当前已知限制，但不批准生产发布。

样本口径继续保留：

- 核心 pass：3 次最终 `pass` + `approve`，但上次真实集成曾 `fail → resolve`
- 宽文档负向：3 次均未误 pass；样本 2 的 `verdict=null`，不能写成 3 次都 fail
- 澄清闭环：3 次均先澄清；样本 1、2 修订后 pass，样本 3 三轮 fail 后 `resolve`
- 漏检 `determinable=false`、`value=null`

## 回滚点

- 本项回滚：`mvp-0.3.23-pre-release-human-risk-acceptance-close` / `81d62b9`
- 功能回滚：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 旧 tag 不移动
- 不 force push `main`，不删除 `main`

## 仍禁止事项

- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、稳定验证、生产发布批准、全并发安全或存储替换已完成

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 不能写成

- 已批准生产发布
- 质量合格
- 风险已消除
- 真实 LLM 多路径已稳定验证
- 以后不会误 pass
- 默认 CI 已覆盖真实闭环
- 可以发布为生产质量结论
