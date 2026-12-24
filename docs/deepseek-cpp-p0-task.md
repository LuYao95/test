# DeepSeek 对 C++ 收口评审结论的再确认与 P0 任务书

对应分享：[DeepSeek 回复](https://chat.deepseek.com/share/qyvjqvy9ayices54fb)  
对应提交材料：`docs/deepseek-cpp-032-plan-review.md`

日期：2026-12-24  
当前 HEAD：`49f9d7e`  
当前运行时基线 tag：`mvp-0.3.2-real-hardening`

## 判断

这份评审结论准确，可以作为 P0 执行依据。但它只是“计划确认”，不是“P0 已完成”。

文档准确复述了上一轮结论，没有新增偏差。可以据此推进。当前状态仍是：

| 项 | 状态 |
|---|---|
| C++ 收口判定 | 已确认为“有条件收口” |
| P0 执行顺序 | 已确认 |
| push 前安全清理 | 已列入，但尚未执行 |
| 纯文档提交 tag 策略 | 已确认：不打 `real-hardening` 新 tag |
| D0 范围 | 已确认，含隔离/权限/迁移/CI 门槛 |
| `49f9d7e` 真实回归 | 未做 |
| 文档提交、push | 未做 |
| 稳定性补样 | 未做 |

所以下一步不是再评审，而是按 P0 顺序执行并回报结果。

## 给实现 AI 的 P0 执行任务书

```text
# 任务：执行 C++ 收口 P0

## 前置状态
- HEAD：49f9d7e，tag：mvp-0.3.2-real-hardening
- 工作区干净
- 评审结论已确认：C++ 为“有条件收口”，不是稳定封版
- 旧 tag 不移动

## 必须按顺序执行

### P0-1 在 49f9d7e 上跑一次真实回归
命令二选一或都跑：
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-032-pass
python -m orchestrator.run --doc examples/sample_doc.md --real-llm --auto-human --workflow-id wf-032-clarify

记录并回报：
- 最终 state
- req_review_status / generation_status / verdict / human_decision / revision_attempt
- 是否与 b9da4ef 上的结果一致或可解释差异
- 是否出现误 pass、漏检、澄清结论被忽略

### P0-2 更新 docs/implementation-status.md
必须写明：
- 真实证据绑定 mvp-0.3.1 / b9da4ef
- mvp-0.3.2 / 49f9d7e 为补测与文档基线
- C++ 为“有条件收口 / 工程收口”，不是稳定封版
- 已知限制：auto-human 测试专用、真实 LLM 有波动、首轮 8–12 条为临时策略、单进程超时、分布式未开始、远程 push 状态
- P0-1 的真实回归结果

### P0-3 提交文档
- 单独 commit，不改运行时代码、不改 Schema、不改 prompt
- commit message 说明是现状文档更新
- 记录新 commit hash

### P0-4 push 前安全检查
逐项确认并回报：
- .gitignore 是否排除 .env、artifacts/、logs/、llm_traces/
- git ls-files 是否包含 .env、API Key、完整 raw_output、真实用户数据
- 仓库是公开还是私有
- 若 artifacts 或 traces 已进仓库，说明处理方式：移除、保留但确认可公开、还是改为忽略
- 真实 LLM trace 即使无 Key，也不建议进公开仓库

### P0-5 git push
- push 到 origin
- 回报远程分支和最新 commit hash

### P0-6 tag 处理
- 纯文档提交不打 real-hardening 新 tag
- 可打 mvp-0.3.2-docs 或不打 tag，记录 commit hash
- 若 P0-1 发现运行时问题并修复，才提交修复并打 mvp-0.3.3-real-hardening，并在文档说明运行时差异

## 禁止事项
- 不移动旧 tag
- 不改运行时代码、Schema、状态机、prompt
- 不把 API Key、完整 raw_output、真实用户数据 push 到公开仓库
- 不进入 P1 稳定性补样和 D0 设计，先完成 P0 并回报
- 不进入阶段 D 实施

## 回报格式
1. P0-1 真实回归结果
2. P0-2 文档更新摘要
3. P0-3 新 commit hash
4. P0-4 安全检查逐项结果
5. P0-5 push 结果
6. P0-6 tag 处理结果
7. 是否有运行时问题需要修复
```

## 验收时要重点看三样

1. P0-1 的真实回归是否与 `b9da4ef` 结果一致或差异可解释；如果 `49f9d7e` 上出现新 fail 或误 pass，先停下，不要 push。
2. P0-4 安全检查是否真的执行，不是只写“已检查”；要求贴 `git ls-files` 关键结果或说明。
3. P0-3 是否纯文档 commit；如果顺手改了运行时代码，tag 策略要重新评估。

## 一句话结论

评审结论没问题，现在让实现 AI 执行 P0 并逐项回报；P0 全部完成且安全检查无泄露后，再进入 P1 稳定性补样和 D0 设计。
