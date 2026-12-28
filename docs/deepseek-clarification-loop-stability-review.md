# 真实 LLM 澄清闭环稳定性补样：正式评审材料

日期：2026-12-28  
说明：本文件是发给 DeepSeek 的沟通稿存档，便于后续回看上下文。当时按约定不入库；现按要求保存到 docs/。本稿本身不改变评审结论，也不等于生产发布批准。

---

请根据以下证据判断：前置是否完成，该项是否按限定范围实现，是否可以进入正式评审。不要假设未写出的能力已经完成。当前不能写成“澄清闭环已稳定验证”“3 次都 pass”或“质量合格”。

说明：本材料是沟通稿，按此前约定不入库。脱敏样本只保留在本地 logs/clarification_loop_stability/，不入库。

建议口径：

> 真实 LLM 澄清闭环稳定性补样与失败诊断已在“显式手动、至少 3 次、脱敏记录、不改审查标准、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和样本记录为准。该结论不包含功能改造、默认 CI、质量合格结论、Redis/S3、同一 workflow_id 内并行或删除 main。本项通过不自动批准下一项开工。

## 1. 前置与提交

1. 已打阶段基线 tag：mvp-0.3.17-wide-doc-negative-sampling-close，指向 cc80307，已 push
2. 旧 tag 未移动：
   - mvp-0.3.16-wide-doc-negative-sampling / d20deda
   - mvp-0.3.15-core-pass-stability-close / fea019d
3. 未打新的 real-hardening tag
4. 验收标准先提交：b62f46a docs: add clarification-loop stability sampling acceptance criteria
5. 诊断文档后提交：c25d375 docs: record clarification-loop stability samples and diagnosis
6. 当前 HEAD / origin/master 均为 c25d375，工作区干净
7. 本项未改运行时代码、状态机、消息信封、Agent Schema、审查 prompt、审查标准，也未改 sample_doc.md

## 2. 本次 3 次真实补样

显式 MAS_RUN_INTEGRATION=1，文档 examples/sample_doc.md。
绑定提交：b62f46a。b62f46a 相对 cc80307 只新增验收标准，运行时未变。
人类门禁使用测试专用 ScriptedHumanGateway。

| 样本 | workflow_id | 开始时间 | state | req_review_status | 澄清 | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|---|---|---|
| 1 | wf-clarify-loop-sample-1 | 2026-12-28T03:04:56Z | COMPLETED | blocked | 是 | pass | approve | 1 |
| 2 | wf-clarify-loop-sample-2 | 2026-12-28T03:05:34Z | COMPLETED | blocked | 是 | pass | approve | 1 |
| 3 | wf-clarify-loop-sample-3 | 2026-12-28T03:06:10Z | COMPLETED | blocked | 是 | fail | resolve | 3 |

- 3 次都 COMPLETED
- 3 次需求审查都是 blocked，都进入 clarification.requested / clarification.provided
- 3 次都写出 clarification/cr-001.json
- 3 次首轮用例审查 fail 原因都引用澄清结论，说明审查看到了澄清结果
- 样本 1、2：首轮 fail，修订 1 次后 pass，最终 approve
- 样本 3：三轮审查都是 fail，修订次数用尽后升级 resolve
- 不能写成“3 次都 pass”
- 漏检三次都是 determinable=false、value=null
- 脱敏摘要不含 API Key、raw_output、llm_traces

## 3. 诊断要点

1. 上次真实集成中澄清路径是 pass → approve，revision_attempt=0。本次样本 1、2 也最终 pass，但都先首轮 fail 再修订。
2. 样本 3 说明澄清后仍可能三轮 fail 再升级 resolve。澄清闭环可以完成人工介入，但不保证最终 pass。
3. 三次都没有跳过澄清直接编写。
4. 3 次样本不能外推为长期稳定 pass 或质量合格。
5. 本项不是功能改造，也不改变审查标准。
6. ScriptedHumanGateway 的澄清质量不等于人工澄清。

## 4. 默认测试

默认 pytest tests/ -v -rs：

103 passed, 5 skipped, 1 warning

5 个 skipped 都是真实集成测试。默认未设置 MAS_RUN_INTEGRATION=1。

## 5. 回滚点

- 本项回滚：mvp-0.3.17-wide-doc-negative-sampling-close / cc80307
- 功能回滚：mvp-0.3.16-wide-doc-negative-sampling / d20deda
- 旧 tag 不移动
- 不 force push main，不删除 main

## 6. 继续禁止

- Redis/S3 / 存储替换
- 同一 workflow_id 内并行
- 删除 main
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、长期稳定 pass 或澄清闭环已稳定验证

请判断：该项是否可以进入正式评审；若可以，结论口径应如何写；本项通过后是否批准下一项，以及下一项只能是什么。
