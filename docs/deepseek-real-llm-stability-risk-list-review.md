# 真实 LLM 多路径稳定性样本汇总与发布前风险清单：正式评审材料

日期：2026-12-28  
说明：本文件是发给 DeepSeek 的沟通稿存档，便于后续回看上下文。当时按约定不入库；现按要求保存到 docs/。本稿本身不改变评审结论，也不等于生产发布批准。

---

请根据以下证据判断：前置是否完成，该项是否按限定范围实现，是否可以进入正式评审。不要假设未写出的能力已经完成。当前不能写成“真实 LLM 多路径已稳定验证”“质量合格”或“可以发布为生产质量结论”。

说明：本材料是沟通稿，按此前约定不入库。本地脱敏样本不入库。

建议口径：

> 真实 LLM 多路径稳定性样本汇总与发布前风险清单已在“只读汇总、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和汇总文档为准。该结论不包含功能改造、默认 CI、质量合格结论、Redis/S3、同一 workflow_id 内并行或删除 main。本项通过不自动批准下一项开工。

## 1. 前置与提交

1. 已打阶段基线 tag：mvp-0.3.19-clarification-loop-stability-close，指向 f5c7a63，已 push
2. 旧 tag 未移动：
   - mvp-0.3.18-clarification-loop-stability / 7fc3326
   - mvp-0.3.17-wide-doc-negative-sampling-close / cc80307
3. 未打新的 real-hardening tag
4. 验收标准先提交：4c467ff docs: add real-LLM stability summary and risk-list acceptance criteria
5. 汇总文档后提交：d87f79c docs: summarize real-LLM stability samples and pre-release risks
6. 当前 HEAD / origin/master 均为 d87f79c，工作区干净
7. 本项未改运行时代码、状态机、消息信封、Agent Schema、审查 prompt、审查标准，也未新增真实 LLM 调用

## 2. 汇总范围

只读汇总三条已收口路径，并保留既有真实集成波动样本：

1. 核心 pass：docs/core-pass-stability-diagnosis.md，绑定 ab75393
2. 宽文档负向：docs/wide-doc-negative-sampling-diagnosis.md，绑定 9e88bc4
3. 澄清闭环：docs/clarification-loop-stability-diagnosis.md，绑定 b62f46a
4. 既有真实集成：docs/real-llm-integration-formal-review-conclusion.md

本地脱敏摘要与已提交诊断交叉核对一致。汇总文档：docs/real-llm-stability-risk-list.md

## 3. 三条路径结果

核心 pass，绑定 ab75393：

| 样本 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|
| 1 | COMPLETED | partial | pass | approve | 1 |
| 2 | COMPLETED | partial | pass | approve | 0 |
| 3 | COMPLETED | partial | pass | approve | 0 |

- 3 次都最终 pass + approve，只能记为本次样本
- 上次真实集成中核心文档曾 fail → resolve，revision_attempt=3
- 不能写成稳定 pass 或质量合格

宽文档负向，绑定 9e88bc4：

| 样本 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|
| 1 | COMPLETED | partial | fail | resolve | 3 |
| 2 | COMPLETED | partial | null | resolve | 0 |
| 3 | COMPLETED | partial | fail | resolve | 3 |

- 3 次都未误 pass
- 不能写成 3 次都审查 fail
- 样本 2 是编写长度门禁拒绝后升级，verdict=null
- 不能写成以后不会误 pass

澄清闭环，绑定 b62f46a：

| 样本 | state | req_review_status | 澄清 | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|---|
| 1 | COMPLETED | blocked | 是 | pass | approve | 1 |
| 2 | COMPLETED | blocked | 是 | pass | approve | 1 |
| 3 | COMPLETED | blocked | 是 | fail | resolve | 3 |

- 3 次都先 blocked 再澄清
- 不能写成 3 次都 pass
- ScriptedHumanGateway 仅测试用

既有真实集成样本保留：

| 路径 | verdict | human_decision | revision_attempt |
|---|---|---|---|
| 澄清闭环 | pass | approve | 0 |
| 核心文档 | fail | resolve | 3 |
| 宽文档 | fail | resolve | 1 |

## 4. 发布前风险清单

汇总文档登记了 R1 到 R9：

- R1 真实模型输出不稳定
- R2 宽文档误 pass：本次未出现，但不能外推
- R3 漏检不可判定
- R4 首轮编写质量波动
- R5 澄清后仍可能无法 pass
- R6 脚本化人类门禁仅测试用
- R7 默认 CI 未覆盖真实闭环
- R8 需求审查口径波动
- R9 编写事实错误由现有门禁拦截

## 5. 默认测试

默认 pytest tests/ -v -rs：

103 passed, 5 skipped, 1 warning

5 个 skipped 都是真实集成测试。默认未设置 MAS_RUN_INTEGRATION=1。

## 6. 回滚点

- 本项回滚：mvp-0.3.19-clarification-loop-stability-close / f5c7a63
- 功能回滚：mvp-0.3.18-clarification-loop-stability / 7fc3326
- 旧 tag 不移动
- 不 force push main，不删除 main

## 7. 继续禁止

- Redis/S3 / 存储替换
- 同一 workflow_id 内并行
- 删除 main
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、稳定验证或生产发布批准

请判断：该项是否可以进入正式评审；若可以，结论口径应如何写；本项通过后是否批准下一项，以及下一项只能是什么。
