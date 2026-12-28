# 真实 LLM 多路径稳定性样本汇总与发布前风险清单

日期：2026-12-28  
范围：只读汇总已收口的真实 LLM 多路径补样结果，登记发布前风险和已知限制。不改运行时，不改审查标准，不新增真实 LLM 调用。

汇总绑定提交：`4c467ff6ad34910dae8dbd2c394083362b8929e6`  
开工基线：`mvp-0.3.19-clarification-loop-stability-close` / `f5c7a63`  
`4c467ff` 相对 `f5c7a63` 只新增验收标准文档，运行时未变。

本地脱敏样本仍保留在：

- `logs/core_pass_stability/`
- `logs/wide_doc_sampling/`
- `logs/clarification_loop_stability/`

上述目录不入库。本汇总以已提交诊断、评审结论和本地脱敏摘要交叉核对为准。

## 三条路径样本汇总

### 1. 核心 pass 路径 `examples/sample_doc_pass.md`

绑定提交：`ab75393`  
评审结论：`docs/core-pass-stability-formal-review-conclusion.md`

| 样本 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|
| 1 | COMPLETED | partial | pass | approve | 1 |
| 2 | COMPLETED | partial | pass | approve | 0 |
| 3 | COMPLETED | partial | pass | approve | 0 |

- 3 次都最终 `pass` + `approve`，只能记为本次样本
- 样本 1 首轮 fail 后修订，说明首轮编写质量有波动
- 三次需求审查都是 `partial`
- 上次真实集成中核心文档曾 `fail → resolve`，`revision_attempt=3`
- 不能写成核心 pass 路径已稳定验证或质量合格

### 2. 宽文档负向路径 `examples/sample_doc_wide.md`

绑定提交：`9e88bc4`  
评审结论：`docs/wide-doc-negative-sampling-formal-review-conclusion.md`

| 样本 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|
| 1 | COMPLETED | partial | fail | resolve | 3 |
| 2 | COMPLETED | partial | null | resolve | 0 |
| 3 | COMPLETED | partial | fail | resolve | 3 |

- 3 次都 `COMPLETED`，均未出现 `verdict=pass` 且最终 `approve` 的误 pass
- 不能写成“3 次都审查 fail”
- 样本 1、3：三轮 fail 后 `resolve`
- 样本 2：编写长度一致性门禁拒绝后升级 `resolve`，未进入用例审查，`verdict=null`
- 上次真实集成中宽文档曾 `fail → resolve`，`revision_attempt=1`
- 不能写成长期稳定 fail、质量合格或以后不会误 pass

### 3. 澄清闭环 `examples/sample_doc.md`

绑定提交：`b62f46a`  
评审结论：`docs/clarification-loop-stability-formal-review-conclusion.md`

| 样本 | state | req_review_status | 澄清 | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|---|
| 1 | COMPLETED | blocked | 是 | pass | approve | 1 |
| 2 | COMPLETED | blocked | 是 | pass | approve | 1 |
| 3 | COMPLETED | blocked | 是 | fail | resolve | 3 |

- 3 次都先 `blocked` 再澄清，审查看得到澄清结论
- 不能写成“3 次都 pass”
- 样本 1、2：首轮 fail，修订 1 次后 `pass → approve`
- 样本 3：三轮 fail 后 `resolve`
- 上次真实集成中澄清路径曾 `pass → approve`，`revision_attempt=0`
- `ScriptedHumanGateway` 仅测试用，不等于人工澄清质量
- 不能写成澄清闭环已稳定验证或质量合格

## 既有真实集成样本

来源：`docs/real-llm-integration-formal-review-conclusion.md`  
这些单次结果保留为波动样本，不因后续补样删除。

| 路径 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|
| 澄清闭环 | COMPLETED | blocked | pass | approve | 0 |
| 核心文档 | COMPLETED | partial | fail | resolve | 3 |
| 宽文档 | COMPLETED | partial | fail | resolve | 1 |

## 发布前风险清单

| 编号 | 风险 | 现有证据 | 当前处理 |
|---|---|---|---|
| R1 | 真实模型输出不稳定 | 核心路径既有 `fail → resolve`，补样 3 次最终 pass；澄清闭环补样 2 次 pass、1 次 fail → resolve | 记为已知限制，不改审查标准 |
| R2 | 宽文档误 pass | 本次 3 次补样未出现 `pass + approve`；样本 2 在编写门禁被拒 | 本次未误 pass，不能外推为以后不会误 pass |
| R3 | 漏检不可判定 | 各路径漏检均为 `determinable=false`、`value=null` | 没有独立金标准，不能写成无漏检 |
| R4 | 首轮编写质量波动 | 核心样本 1、澄清样本 1/2 都先首轮 fail 再修订 | 允许修订，不把单次 pass 写成稳定 |
| R5 | 澄清后仍可能无法 pass | 澄清样本 3 三轮 fail 后 `resolve` | 澄清闭环可完成人工介入，但不保证最终 pass |
| R6 | 脚本化人类门禁 | 补样使用 `ScriptedHumanGateway` / `--auto-human` | 仅测试用，不等于真实人工澄清或验收 |
| R7 | 默认 CI 未覆盖真实闭环 | 默认 `pytest` 跳过真实集成 | 真实集成仍需显式 `MAS_RUN_INTEGRATION=1` |
| R8 | 需求审查口径波动 | 核心/宽文档多为 `partial`；澄清路径为 `blocked` | 只记录样本，不写成文档质量合格 |
| R9 | 编写事实错误 | 宽文档样本 2 出现长度标注与实际字符串不一致 | 现有门禁拦截后升级，不因此放宽校验 |

## 已知限制

1. 真实模型输出不稳定，每条路径 3 次样本不能外推为长期稳定。
2. 单次 pass 不能写成质量合格。
3. 单次 fail 不能写成质量合格，也不能写成长期稳定 fail。
4. 本次宽文档未误 pass，不代表以后不会误 pass。
5. 漏检没有独立金标准。
6. `--auto-human` / `ScriptedHumanGateway` 仅用于测试。
7. 真实集成默认跳过，不默认进 CI。
8. 当前 SQLite / 本地 artifacts / `InMemoryBus` 不替换。
9. 本汇总不是生产监控，也不是发布批准。

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 不能写成

- 真实 LLM 多路径已稳定验证
- 核心 pass 路径已稳定验证
- 宽文档负向路径已稳定验证
- 澄清闭环已稳定验证
- 3 次都 pass，或 3 次都 fail
- 质量合格
- 以后不会误 pass
- 真实 LLM 集成测试已完成
- 默认 CI 已覆盖真实闭环
- 可以发布为生产质量结论

## 继续禁止

- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、全并发安全或存储替换已完成
