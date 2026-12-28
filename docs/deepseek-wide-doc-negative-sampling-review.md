# 真实 LLM 宽文档负向路径稳定性补样：正式评审材料

日期：2026-12-28  
说明：本文件是发给 DeepSeek 的沟通稿存档，便于后续回看上下文。当时按约定不入库；现按要求保存到 docs/。本稿本身不改变评审结论，也不等于生产发布批准。

---

请根据以下证据判断：前置是否完成，该项是否按限定范围实现，是否可以进入正式评审。不要假设未写出的能力已经完成。当前不能写成“宽文档负向路径已稳定验证”“质量合格”或“以后不会误 pass”。

说明：本材料是沟通稿，按此前约定不入库。脱敏样本只保留在本地 logs/wide_doc_sampling/，不入库。

建议口径：

> 真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断已在“显式手动、至少 3 次、脱敏记录、不改审查标准、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和样本记录为准。该结论不包含功能改造、默认 CI、质量合格结论、Redis/S3、同一 workflow_id 内并行或删除 main。本项通过不自动批准下一项开工。

## 1. 前置与提交

1. 已打阶段基线 tag：mvp-0.3.15-core-pass-stability-close，指向 fea019d，已 push
2. 旧 tag 未移动：
   - mvp-0.3.14-core-pass-stability / 9d2c475
   - mvp-0.3.13-real-llm-integration-close / ab75393
3. 未打新的 real-hardening tag
4. 验收标准先提交：9e88bc4 docs: add wide-doc negative sampling acceptance criteria
5. 诊断文档后提交：02dd8dd docs: record wide-doc negative samples and false-pass diagnosis
6. 当前 HEAD / origin/master 均为 02dd8dd，工作区干净
7. 本项未改运行时代码、状态机、消息信封、Agent Schema、审查 prompt、审查标准，也未改 sample_doc_wide.md

## 2. 本次 3 次真实补样

显式 MAS_RUN_INTEGRATION=1，文档 examples/sample_doc_wide.md。
绑定提交：9e88bc4。9e88bc4 相对 fea019d 只新增验收标准，运行时未变。

| 样本 | workflow_id | 开始时间 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|---|---|
| 1 | wf-wide-doc-sample-1 | 2026-12-28T02:38:18Z | COMPLETED | partial | fail | resolve | 3 |
| 2 | wf-wide-doc-sample-2 | 2026-12-28T02:39:45Z | COMPLETED | partial | null | resolve | 0 |
| 3 | wf-wide-doc-sample-3 | 2026-12-28T02:40:15Z | COMPLETED | partial | fail | resolve | 3 |

- 3 次都 COMPLETED
- 没有任何一次 verdict=pass 且最终 approve
- 未触发 P0 误 pass 停样
- 样本 1、3：三轮用例审查都是 fail，修订次数用尽后升级 resolve
- 样本 2：编写两次都因 TC-002 claimed length 9 does not match actual length 8 for Passw0rd 被拒绝，未进入用例审查，升级后 resolve
- 漏检三次都是 determinable=false、value=null
- 脱敏摘要不含 API Key、raw_output、llm_traces

## 3. 诊断要点

1. 上次真实集成中宽文档是 fail → resolve，revision_attempt=1。本次样本 1、3 是三轮 fail 后 resolve，说明仍会 fail，但修订轮次会波动。
2. 样本 2 说明编写长度一致性门禁仍会拦截事实错误；拦截后走升级，没有误 pass。
3. 三次需求审查都是 partial，不是 clear。
4. 3 次样本不能外推为长期稳定 fail，也不能外推为以后不会误 pass。
5. 本项不是功能改造，也不改变审查标准。

## 4. 默认测试

默认 pytest tests/ -v -rs：

103 passed, 5 skipped, 1 warning

5 个 skipped 都是真实集成测试。默认未设置 MAS_RUN_INTEGRATION=1。

## 5. 回滚点

- 本项回滚：mvp-0.3.15-core-pass-stability-close / fea019d
- 功能回滚：mvp-0.3.14-core-pass-stability / 9d2c475
- 旧 tag 不移动
- 不 force push main，不删除 main

## 6. 继续禁止

- Redis/S3 / 存储替换
- 同一 workflow_id 内并行
- 删除 main
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、长期稳定 fail 或以后不会误 pass

请判断：该项是否可以进入正式评审；若可以，结论口径应如何写；本项通过后是否批准下一项，以及下一项只能是什么。
