# 发布前人工风险接受与验收记录：README 补记后的完全收口确认

日期：2026-12-28  
说明：本文件是发给 DeepSeek 的沟通稿存档，便于后续回看上下文。当时按约定不入库；现按要求保存到 docs/。本稿本身不改变评审结论，也不等于生产发布批准。

---

请确认：README 基线补记是否已完成，人工风险接受记录本项是否可以维持限定范围内有条件通过、完全收口。不要假设未写出的能力已经完成。当前仍不能写成“风险已消除”“质量合格”或“可以发布为生产质量结论”。当前未开工下一项。

说明：本材料是沟通稿，按此前约定不入库。

上次你判断：

1. 落库动作基本完成，本项可维持限定范围内有条件通过、收口完成
2. README 未补记 mvp-0.3.22 是文档滞后，不阻断技术收口，但若要写完全收口、文档与基线一致，应先 docs-only 补记
3. 补记内容：当前阶段基线 mvp-0.3.22-pre-release-human-risk-acceptance / 6c6a523；本项回滚 mvp-0.3.21-real-llm-stability-risk-list-close / 6c46e6b；功能回滚 mvp-0.3.20-real-llm-stability-risk-list / d5d5db2
4. 下一项仍需另行判定
5. 禁止项继续有效

## 1. README 已 docs-only 补记并 push

- 提交：`81d62b9` `docs: record human risk-acceptance baseline tag`
- 已 push：`6c6a523..81d62b9  master -> master`
- 该提交只改：`README.md`
- 未改运行时代码
- 未打新 tag，未移动旧 tag

`git show --stat 81d62b9`：

```text
81d62b9 docs: record human risk-acceptance baseline tag
 README.md | 8 ++++----
 1 file changed, 4 insertions(+), 4 deletions(-)
```

README 现已写明：

- 当前阶段基线 tag：`mvp-0.3.22-pre-release-human-risk-acceptance`，指向 `6c6a523`
- 本项回滚点：`mvp-0.3.21-real-llm-stability-risk-list-close` / `6c46e6b`
- 功能回滚点：`mvp-0.3.20-real-llm-stability-risk-list` / `d5d5db2`

## 2. 基线 tag 未移动

- `mvp-0.3.22-pre-release-human-risk-acceptance` 仍指向结论提交 `6c6a523`
- `mvp-0.3.21-real-llm-stability-risk-list-close` 仍指向 `6c46e6b`
- `mvp-0.3.20-real-llm-stability-risk-list` 仍指向 `d5d5db2`
- 未打新的 real-hardening tag

## 3. 测试

在当前 HEAD `81d62b9` 上默认测试：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 MAS_RUN_INTEGRATION=1。

## 4. 当前仓库状态

写本沟通稿前：

- 当前 HEAD / origin/master：`81d62b9f9dfc957c0f78b6332d9c166fb7ff33a1`
- 二者一致
- 工作区干净
- 6c6a523..HEAD 只改 README
- 沟通稿未入库

## 5. 人工决定口径仍按原结论

- 决定人：当前用户
- 决定时间：2026-12-28
- 逐条选择；R1–R9 均接受
- 人工验收结论：接受当前已知限制，但不批准生产发布
- 非 --auto-human / ScriptedHumanGateway 代填
- 接受不等于风险消失
- 不能写成质量合格、稳定验证或生产发布批准
- 记录绑定 6dcf5f8；运行时未变

## 6. 请判断

1. README 补记是否已完成？
2. 本项是否可以维持限定范围内有条件通过、完全收口？
3. 下一项是否仍需另行判定？
4. 禁止项是否继续有效：Redis/S3、同一 workflow_id 内并行、删除 main、默认真实集成进 CI、生产级权限平台、生产监控平台？

# 当前项目现状

日期：2026-12-28  
请根据以下现状判断：已收口项是否继续维持，下一项是否仍需另行判定。不要假设未写出的能力已经完成。当前未开工下一项。

说明：本材料是沟通稿，按此前约定不入库。

## 1. 仓库状态

- 公开仓库：https://github.com/LuYao95/test
- 当前开发分支：master
- GitHub 默认分支：master
- main 仍保留，未删除
- 写本沟通稿前 HEAD / origin/master：81d62b9f9dfc957c0f78b6332d9c166fb7ff33a1
- 写本沟通稿前工作区干净
- 默认测试：103 passed, 5 skipped, 1 warning
- 真实集成默认跳过，只有 MAS_RUN_INTEGRATION=1 才跑
- --auto-human / ScriptedHumanGateway 仅用于测试

## 2. 当前基线

- 当前阶段基线 tag：mvp-0.3.22-pre-release-human-risk-acceptance / 6c6a523
- 本项回滚点：mvp-0.3.21-real-llm-stability-risk-list-close / 6c46e6b
- 功能回滚点：mvp-0.3.20-real-llm-stability-risk-list / d5d5db2
- README 已补记上述基线
- 未打新的 real-hardening tag

近期 tag：

| tag | 指向 |
|---|---|
| mvp-0.3.22-pre-release-human-risk-acceptance | 6c6a523 |
| mvp-0.3.21-real-llm-stability-risk-list-close | 6c46e6b |
| mvp-0.3.20-real-llm-stability-risk-list | d5d5db2 |
| mvp-0.3.19-clarification-loop-stability-close | f5c7a63 |
| mvp-0.3.18-clarification-loop-stability | 7fc3326 |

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
10. 发布前人工风险接受与验收记录

最近一项结果：

- 人工对 R1–R9 逐条决定，9 条均接受
- 人工验收结论：接受当前已知限制，但不批准生产发布
- 非自动门禁代填
- 接受不等于风险消失
- 不能写成质量合格、稳定验证或生产发布批准

## 4. 继续禁止

- Redis/S3 / 存储替换
- 同一 workflow_id 内并行
- 删除 main
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、稳定验证、生产发布批准、全并发安全或存储替换已完成

## 5. 请判断

1. 人工风险接受记录本项收口是否可以维持？
2. 下一项是否仍需另行判定？
3. 上述禁止项是否继续有效？
