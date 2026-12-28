# 发布前人工风险接受与验收记录：正式评审材料

日期：2026-12-28  
说明：本文件是发给 DeepSeek 的沟通稿存档，便于后续回看上下文。当时按约定不入库；现按要求保存到 docs/。本稿本身不改变评审结论，也不等于生产发布批准。

---

请根据以下证据判断：前置是否完成，该项是否按限定范围实现，是否可以进入正式评审。不要假设未写出的能力已经完成。当前不能写成“质量合格”“风险已消除”或“可以发布为生产质量结论”。

说明：本材料是沟通稿，按此前约定不入库。

建议口径：

> 发布前人工风险接受与验收记录已在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和人工决定记录为准。该结论不包含功能改造、默认 CI、质量合格结论、生产发布批准、Redis/S3、同一 workflow_id 内并行或删除 main。本项通过不自动批准下一项开工。

## 1. 前置与提交

1. 已打阶段基线 tag：mvp-0.3.21-real-llm-stability-risk-list-close，指向 6c46e6b，已 push
2. 旧 tag 未移动：
   - mvp-0.3.20-real-llm-stability-risk-list / d5d5db2
   - mvp-0.3.19-clarification-loop-stability-close / f5c7a63
3. 未打新的 real-hardening tag
4. 验收标准先提交：6dcf5f8 docs: add pre-release human risk-acceptance acceptance criteria
5. 人工决定记录后提交：da11db9 docs: record human acceptance of pre-release risks R1-R9
6. 当前 HEAD / origin/master 均为 da11db9，工作区干净
7. 本项未改运行时代码、状态机、消息信封、Agent Schema、审查 prompt、审查标准，也未新增真实 LLM 调用

## 2. 人工决定

决定人：当前用户
决定时间：2026-12-28
决定方式：逐条明确选择接受或不接受。本次决定不由 --auto-human / ScriptedHumanGateway 代填。
风险来源：docs/real-llm-stability-risk-list.md
记录文档：docs/pre-release-human-risk-acceptance.md
记录绑定提交：6dcf5f8。6dcf5f8 相对 6c46e6b 只新增验收标准，运行时未变。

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

人工验收结论：

> 接受当前已知限制，但不批准生产发布。

- 9 条风险均被判定为接受，作为发布前已知限制保留
- 接受不等于风险消失
- 该结论只覆盖是否接受当前已知限制
- 不能写成质量合格、稳定验证或生产发布批准

## 3. 样本口径继续保留

- 核心 pass：3 次最终 pass + approve，但上次真实集成曾 fail → resolve
- 宽文档负向：3 次均未误 pass；样本 2 的 verdict=null，不能写成 3 次都 fail
- 澄清闭环：3 次均先澄清；样本 1、2 修订后 pass，样本 3 三轮 fail 后 resolve
- 漏检 determinable=false、value=null
- ScriptedHumanGateway 仅测试用

## 4. 默认测试

默认 pytest tests/ -v -rs：

103 passed, 5 skipped, 1 warning

5 个 skipped 都是真实集成测试。默认未设置 MAS_RUN_INTEGRATION=1。

## 5. 回滚点

- 本项回滚：mvp-0.3.21-real-llm-stability-risk-list-close / 6c46e6b
- 功能回滚：mvp-0.3.20-real-llm-stability-risk-list / d5d5db2
- 旧 tag 不移动
- 不 force push main，不删除 main

## 6. 继续禁止

- Redis/S3 / 存储替换
- 同一 workflow_id 内并行
- 删除 main
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、稳定验证或生产发布批准

请判断：该项是否可以进入正式评审；若可以，结论口径应如何写；本项通过后是否批准下一项，以及下一项只能是什么。
