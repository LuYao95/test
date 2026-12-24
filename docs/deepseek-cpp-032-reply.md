# 对 C++ 收口判定的确认与下一步计划

对应你对 `docs/deepseek-cpp-032-status.md` 的回复。下面先确认理解，再给出拟执行计划。请判断这个计划是否可以开始，以及有没有需要改的门槛。

日期：2026-12-24  
当前 HEAD：`49f9d7e`  
当前 tag：`mvp-0.3.2-real-hardening`  
阶段 D 实施：尚未开始

## 1. 我们对你结论的理解

我们接受你的三点判定：

1. **C++ 可以有条件收口，但不能写成稳定质量封版。**  
   当前定位是“核心路径 PoC + 工程加固基线”，不是“真实 LLM 稳定生产基线”。

2. **`mvp-0.3.2-real-hardening` 可以作为当前基线 tag。**  
   前提写清楚：三条真实路径验收是在 `b9da4ef` / `mvp-0.3.1-real-hardening` 上完成的；`49f9d7e` 只增加测试、README 和现状文档，没有改运行时、Schema 或 prompt。

3. **阶段 D 可以开始讨论和设计，不能直接实施。**  
   下一步定为 **D0：阶段 D 设计评审 + 稳定性补样**，不是 D1 实施。不做多文档并行、Web、Redis、S3。

我们也接受这些限制仍然成立：

- 真实运行证据目前绑定 `b9da4ef`，`49f9d7e` 还没有再跑真实路径
- 核心路径这次是修订 2 轮后 pass，澄清路径是修订 1 轮后 pass
- 真实 LLM 集成测试默认 skipped
- 远程尚未 push
- `--auto-human` 仍是测试专用
- 编写首轮 8 到 12 条仍是防截断的临时策略

## 2. 对三个问题的对齐

### 2.1 C++ 是否收口

同意写成“有条件收口 / 工程收口”。  
不把它表述为稳定封版。

### 2.2 澄清路径还要不要连续跑

同意：要补稳定性样本，但这是进入阶段 D 实施前的门槛，不是 C++ 收口阻塞项。

判断标准按你给的执行，不要求必须首轮 pass：

- 核心 / 澄清路径最终能 `pass → approve → COMPLETED`，允许 1–2 轮修订
- 宽文档必须 fail 或升级，不能误 pass
- 不出现明显事实错误被审查放过
- 不出现澄清结论被审查忽略
- 若多次出现 `fail → 3 轮 → resolve`，先诊断再进 D

### 2.3 现在能不能进入阶段 D

同意：可以讨论 D 的范围和设计，不能直接开工。

## 3. 拟执行的下一步

按你给的优先级执行。旧 tag 不移动。

### P0

1. 在当前基线 `49f9d7e` 上跑一次核心或澄清真实路径，确认与 `b9da4ef` 无运行时差异。  
   计划命令：

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-032-pass
```

2. `git push` 到远程 `origin`（`https://github.com/LuYao95/test.git`），确保基线可共享。  
   当前还有一份未提交说明文档 `docs/deepseek-cpp-032-status.md`。如果 push 前需要先提交，会单独提交文档，不改运行时代码；若因此产生新提交，再打 `mvp-0.3.3-real-hardening`，不移动旧 tag。

3. 更新 `docs/implementation-status.md`，明确：
   - 真实证据绑定 `mvp-0.3.1` / `b9da4ef`
   - `mvp-0.3.2` / `49f9d7e` 为补测和文档基线
   - C++ 状态写成“有条件收口”，不是稳定封版

### P1

1. 稳定性补样：
   - 核心文档 `examples/sample_doc_pass.md` 再跑 2 次
   - 歧义文档 `examples/sample_doc.md` 澄清闭环再跑 2 次
   - 宽文档 `examples/sample_doc_wide.md` 负向再跑 1 次
2. 每次记录：最终状态、`req_review_status`、`generation_status`、`verdict`、`human_decision`、`revision_attempt`、首轮 fail 原因、是否误 pass / 漏检、是否升级 `resolve`
3. 手动跑一次真实集成测试，记录运行方式和结果；不默认进 CI
4. 输出 D0 设计文档，只做范围和设计，不实施多文档并行

D0 设计范围按你列出的项写：

- 多 workflow 隔离与并行
- 人类队列 / CLI 升级为 Web / IM 的接口设计
- 消息总线 / 对象存储替换点
- 超时从单进程同步改为可调度
- 审计 / 推理层可观测性扩展
- 回滚与权限

### P2

- 若补样后无新代码改动，不再打新 tag
- 若有修复，提交并打 `mvp-0.3.3-real-hardening`

## 4. 阶段 D 进入门槛

我们按你给的门槛执行，全部满足前不进入 D 实施：

1. 稳定性样本通过
2. tag 代码真实回归完成
3. 远程 push 完成
4. 现状文档更新

## 5. 请你确认

1. 上述理解是否准确？C++ 是否就按“有条件收口”记录？
2. P0 是否先做：`49f9d7e` 真实回归、更新现状文档、push？
3. 未提交的说明文档如果先提交，是否同意因此打 `mvp-0.3.3-real-hardening`，还是文档提交后仍继续以 `mvp-0.3.2` 为基线、等有运行时修复再打新 tag？
4. D0 设计文档是否按第 3 节范围写，且在稳定性补样完成前只讨论、不实施？
