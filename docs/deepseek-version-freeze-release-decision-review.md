# 版本冻结与发布决策记录：正式评审材料

日期：2026-12-28  
说明：本文件是发给 DeepSeek 的沟通稿存档，便于后续回看上下文。当时按约定不入库；现按要求保存到 docs/。本稿本身不改变评审结论，也不等于生产发布批准。

---

请根据以下证据判断：前置是否完成，该项是否按限定范围实现，是否可以进入正式评审。不要假设未写出的能力已经完成。当前不能写成“已批准生产发布”“质量合格”或“风险已消除”。

说明：本材料是沟通稿，按此前约定不入库。

建议口径：

> 版本冻结与发布决策记录已在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和人工发布决策记录为准。该结论不包含功能改造、默认 CI、质量合格结论、生产发布批准、Redis/S3、同一 workflow_id 内并行或删除 main。本项通过不自动批准下一项开工。

## 1. 前置与提交

1. 已打阶段基线 tag：mvp-0.3.23-pre-release-human-risk-acceptance-close，指向 81d62b9，已 push
2. 旧 tag 未移动：
   - mvp-0.3.22-pre-release-human-risk-acceptance / 6c6a523
   - mvp-0.3.21-real-llm-stability-risk-list-close / 6c46e6b
3. 未打新的 real-hardening tag
4. 验收标准先提交：43dcb59 docs: add version-freeze and release-decision acceptance criteria
5. 人工决策记录后提交：d3a773f docs: record human decision to enter release candidate without production approval
6. 当前 HEAD / origin/master 均为 d3a773f，工作区干净
7. 本项未改运行时代码、状态机、消息信封、Agent Schema、审查 prompt、审查标准，也未新增真实 LLM 调用

## 2. 人工发布决策

决定人：当前用户
决定时间：2026-12-28
决定方式：逐项明确选择。本次决定不由 --auto-human / ScriptedHumanGateway 代填。
记录文档：docs/version-freeze-release-decision.md
记录绑定提交：43dcb59。43dcb59 相对 81d62b9 只新增验收标准，运行时未变。

人工发布决策：

> 进入发布候选，但不批准生产发布。

发布范围：

- 仓库：https://github.com/LuYao95/test
- 分支：master
- 当前阶段基线：mvp-0.3.22-pre-release-human-risk-acceptance / 6c6a523
- 默认运行：Mock
- 真实 LLM：仅显式 --real-llm 或 MAS_RUN_INTEGRATION=1
- 默认 CI：不跑真实集成
- --auto-human / ScriptedHumanGateway 仅测试用

回滚点：

- 本项回滚：mvp-0.3.23-pre-release-human-risk-acceptance-close / 81d62b9
- 功能回滚：mvp-0.3.22-pre-release-human-risk-acceptance / 6c6a523

仍禁止：

- Redis/S3 / 存储替换
- 同一 workflow_id 内并行
- 删除 main
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台

## 3. 已知限制继续保留

- R1–R9 均已由人工接受，作为发布前已知限制保留
- 既有人工验收结论：接受当前已知限制，但不批准生产发布
- 核心 pass：3 次最终 pass + approve，但上次真实集成曾 fail → resolve
- 宽文档负向：3 次均未误 pass；样本 2 的 verdict=null，不能写成 3 次都 fail
- 澄清闭环：3 次均先澄清；样本 1、2 修订后 pass，样本 3 三轮 fail 后 resolve
- 漏检不可判定
- 进入发布候选不等于生产发布批准
- 风险接受不等于风险消失

## 4. 默认测试

默认 pytest tests/ -v -rs：

103 passed, 5 skipped, 1 warning

5 个 skipped 都是真实集成测试。默认未设置 MAS_RUN_INTEGRATION=1。

## 5. 回滚点

- 本项回滚：mvp-0.3.23-pre-release-human-risk-acceptance-close / 81d62b9
- 功能回滚：mvp-0.3.22-pre-release-human-risk-acceptance / 6c6a523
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
