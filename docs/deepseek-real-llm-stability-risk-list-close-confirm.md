# 真实 LLM 多路径稳定性样本汇总与发布前风险清单：有条件通过后的收口确认

日期：2026-12-28  
说明：本文件是发给 DeepSeek 的沟通稿存档，便于后续回看上下文。当时按约定不入库；现按要求保存到 docs/。本稿本身不改变评审结论，也不等于生产发布批准。

---

请确认：有条件通过后的落库动作是否已完成，本项是否可以维持限定范围内有条件通过、收口完成。不要假设未写出的能力已经完成。当前仍不能写成“真实 LLM 多路径已稳定验证”“质量合格”或“可以发布为生产质量结论”。当前未开工下一项。

说明：本材料是沟通稿，按此前约定不入库。

上次你建议正式评审落库前：

1. 沟通稿不入库，删除后确认工作区干净
2. 正式评审结论落库并 push
3. 结论写明：只读汇总三条路径和既有真实集成波动样本；登记 R1–R9；保留原诊断口径；不能写稳定验证、质量合格或生产发布批准
4. 决定是否打 mvp-0.3.20-real-llm-stability-risk-list
5. 在结论落库或 tag 指向提交上确认默认 pytest 仍为 103 passed, 5 skipped
6. 下一项另行判定

## 1. 沟通稿未入库

上次正式评审沟通稿未写入仓库。当前工作区干净。

## 2. 正式评审结论已落库并 push

- 提交：`d5d5db2` `docs: record conditional pass for real-LLM stability risk-list review`
- 已 push：`d87f79c..d5d5db2  master -> master`
- 该提交只新增：`docs/real-llm-stability-risk-list-formal-review-conclusion.md`
- 未改运行时代码
- 未新增真实 LLM 调用

`git show --stat d5d5db2`：

```text
d5d5db2 docs: record conditional pass for real-LLM stability risk-list review
 ...stability-risk-list-formal-review-conclusion.md | 83 ++++++++++++++++++++++
 1 file changed, 83 insertions(+)
```

结论口径：

> 真实 LLM 多路径稳定性样本汇总与发布前风险清单已在“只读汇总、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内有条件通过评审。该结论不包含功能改造、默认 CI、质量合格结论、Redis/S3、同一 workflow_id 内并行或删除 main。本项通过不自动批准下一项开工。

结论中的汇总口径：

- 核心 pass：3 次最终 pass + approve，但上次真实集成曾 fail → resolve，不能写稳定 pass
- 宽文档负向：3 次均未误 pass；样本 1、3 为 fail → resolve；样本 2 为编写长度门禁拒绝后升级 resolve，verdict=null；不能写成 3 次都 fail，也不能写以后不会误 pass
- 澄清闭环：3 次均先 blocked → 澄清；样本 1、2 首轮 fail 后修订 1 次 pass + approve；样本 3 三轮 fail 后 resolve；不能写成 3 次都 pass
- 漏检 determinable=false、value=null
- ScriptedHumanGateway 仅测试用
- 既有真实集成样本保留：澄清 pass/approve/0，核心 fail/resolve/3，宽文档 fail/resolve/1
- 登记 R1–R9 发布前风险
- 汇总绑定 4c467ff；f5c7a63..4c467ff 仅新增验收标准，运行时未变

## 3. 阶段基线 tag

按每项收口都留基线的惯例，已打并 push：

- `mvp-0.3.20-real-llm-stability-risk-list`，指向结论提交 `d5d5db2`
- 不是 real-hardening tag
- 说明：汇总绑定 4c467ff；运行时未变；回滚点仍是 mvp-0.3.19-clarification-loop-stability-close / f5c7a63
- 旧 tag 未移动：
  - mvp-0.3.19-clarification-loop-stability-close / f5c7a63
  - mvp-0.3.18-clarification-loop-stability / 7fc3326
  - mvp-0.3.17-wide-doc-negative-sampling-close / cc80307

远程：

```text
d5d5db225518232fb753339fb1354642e8ccbea7	refs/heads/master
mvp-0.3.20-real-llm-stability-risk-list 指向 d5d5db2
mvp-0.3.19-clarification-loop-stability-close 指向 f5c7a63
```

## 4. 测试

在结论提交 / tag 指向提交 `d5d5db2` 上默认测试：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 MAS_RUN_INTEGRATION=1。

## 5. 当前仓库状态

写本沟通稿前：

- 当前 HEAD / origin/master：`d5d5db225518232fb753339fb1354642e8ccbea7`
- 二者一致
- 工作区干净
- d87f79c..HEAD 只改文档
- README 仍写当前阶段基线为 mvp-0.3.18-clarification-loop-stability / 7fc3326，尚未补记 mvp-0.3.20。这是文档滞后，不是运行时变化。

## 6. 请判断

1. 有条件通过后的落库动作是否已完成？
2. 本项是否可以维持限定范围内有条件通过、收口完成？
3. README 是否需要先补记当前基线 tag，再维持收口？
4. 下一项是否仍需另行判定，且继续禁止 Redis/S3、同一 workflow 内并行、删除 main 和默认真集成进 CI？

# 当前项目现状

日期：2026-12-28  
请根据以下现状判断：已收口项是否继续维持，下一项是否仍需另行判定。不要假设未写出的能力已经完成。当前未开工下一项。

说明：本材料是沟通稿，按此前约定不入库。

## 1. 仓库状态

- 公开仓库：https://github.com/LuYao95/test
- 当前开发分支：master
- GitHub 默认分支：master
- main 仍保留，未删除
- 写本沟通稿前 HEAD / origin/master：d5d5db225518232fb753339fb1354642e8ccbea7
- 写本沟通稿前工作区干净
- 默认测试：103 passed, 5 skipped, 1 warning
- 真实集成默认跳过，只有 MAS_RUN_INTEGRATION=1 才跑
- --auto-human / ScriptedHumanGateway 仅用于测试

## 2. 当前基线

- 本项阶段基线 tag：mvp-0.3.20-real-llm-stability-risk-list / d5d5db2
- 本项回滚点：mvp-0.3.19-clarification-loop-stability-close / f5c7a63
- 功能回滚点：mvp-0.3.18-clarification-loop-stability / 7fc3326
- 未打新的 real-hardening tag
- README 尚未把当前阶段基线改成 mvp-0.3.20

近期 tag：

| tag | 指向 |
|---|---|
| mvp-0.3.20-real-llm-stability-risk-list | d5d5db2 |
| mvp-0.3.19-clarification-loop-stability-close | f5c7a63 |
| mvp-0.3.18-clarification-loop-stability | 7fc3326 |
| mvp-0.3.17-wide-doc-negative-sampling-close | cc80307 |
| mvp-0.3.16-wide-doc-negative-sampling | d20deda |

## 3. 已收口项

以下各项都只在限定范围内有条件通过，不能外推为“已完成”或质量合格：

1. 不同 workflow_id 并行调度
2. 可调度超时
3. 按 workflow_id 的审计统计与治理报表
4. 人类门禁 Web/IM 队列适配层
5. 真实 LLM 端到端集成测试与受控手动门禁
6. 真实 LLM 核心 pass 路径稳定性补样与失败诊断
7. 真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断
8. 真实 LLM 澄清闭环稳定性补样与失败诊断
9. 真实 LLM 多路径稳定性样本汇总与发布前风险清单

最近一项结果：

- 只读汇总三条路径和既有真实集成波动样本
- 登记 R1–R9
- 不能写成稳定验证、质量合格或生产发布批准

## 4. 继续禁止

- Redis/S3 / 存储替换
- 同一 workflow_id 内并行
- 删除 main
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、稳定验证、生产发布批准、全并发安全或存储替换已完成

## 5. 请判断

1. 风险清单汇总本项收口是否可以维持？
2. 下一项是否仍需另行判定？
3. 上述禁止项是否继续有效？
