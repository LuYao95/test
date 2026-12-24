# DeepSeek 对 P1 / D0 现状的评审结论

对应分享：[DeepSeek 回复](https://chat.deepseek.com/share/j6w0pkc0xp3cm80f47)  
对应提交材料：`docs/deepseek-p1-d0-status.md`

日期：2026-12-24  
当前 HEAD：`bd950cd`  
当前本地运行时 tag：`mvp-0.3.3-real-hardening`  
远程：`origin/master` 仍停在 `0411772`，尚未 push `bd950cd`

说明：实现侧不能直接与 DeepSeek 对话。本文整理 DeepSeek 本轮判定，供继续转发确认。阶段 D 实施尚未开始。

## 总体判断

- **P1：有条件通过。** 补样已完成，阻塞性误拒已修，修复后核心/澄清/宽负向都有符合标准的样本；但不能写成“稳定封版”，也不能据此直接进入阶段 D 实施。
- **`mvp-0.3.3-real-hardening` / `bd950cd`：** 可以作为新的本地运行时基线，但必须先 push 并完成公开仓库安全检查；旧 tag 不移动。
- **`wf-p1-clarify-4`：** 这类“澄清回答不完整但审查 pass”必须作为 D 实施前的 P0 风险关闭。它直接违反“不出现澄清结论被忽略/漏检”标准。
- **D0 设计：** 可以进入评审，但评审通过前继续禁止阶段 D 实施。

## 逐项回答

### 1. P1 是否达到稳定性门槛？

有条件达到“补样完成”门槛，未达到“D 实施前全部门槛”。

已满足：

- 修复后核心路径有 `pass → approve → COMPLETED` 样本
- 修复后澄清闭环有 `pass → approve → COMPLETED` 样本，含首轮 pass
- 宽文档负向仍 `fail → resolve`，未误 pass
- 补样中发现的误拒已修复并补单测
- `63 passed, 1 skipped`，手动集成测试 `1 passed`
- 失败样本保留在 `docs/p1-stability-result.md`，没有只报成功

未满足：

- `mvp-0.3.3` 尚未 push，远程基线未共享
- D0 设计尚未评审
- `wf-p1-clarify-4` 漏检风险未关闭
- 真实 LLM 仍有波动，修复前多次 `fail → 3 轮 → resolve`
- 集成测试只验证配置可加载，不覆盖真实三 Agent 闭环
- `--auto-human` 仍是测试专用、样例特化规则

所以 P1 应记录为：**补样完成、阻塞误拒已修、有条件通过；不是稳定封版。**

### 2. `wf-p1-clarify-4` 是否必须先修？

必须先修，至少要在 D 实施前关闭。

问题本质：澄清问题已经问了会话过期，回答却是“按文档已写明规则执行”的套话，编写因此省略会话用例，审查仍给 pass。这说明：

- 澄清回答完整性没有运行时校验
- 审查只按原文已写核心路径判断，未检查“已被提问但回答不完整”的主题
- 存在“澄清结论被忽略/漏检”的路径

建议修法：

- 在进入编写前校验：每个 blocking/澄清问题的回答必须覆盖问题主题，套话、空回答、答非所问、复合问题漏答都拒绝
- 审查输入继续带 `clarification_ref`，并增加规则：已被提问的澄清主题，若回答不完整，不得因原文未写而 pass
- 补 FakeLLM 测试：套话回答被拒绝；复合问题漏答被拒绝；完整回答后审查可 pass
- 用真实模式重跑澄清路径至少 1 次，确认不再出现“套话 pass”

这会改运行时，需新 commit。`mvp-0.3.3` 已打 tag，不移动；修完打 `mvp-0.3.4-real-hardening`。

### 3. `mvp-0.3.3-real-hardening` 是否可作为新运行时基线？

可以作为新的本地运行时基线，但 push 前必须完成安全检查，push 后才算远程基线。

需要做：

- 确认公开仓库 `LuYao95/test` 中 `.env`、`artifacts/`、`logs/`、`llm_traces/`、完整 `raw_output`、真实用户数据均未入库
- 确认默认分支问题：远程 `origin/master` 停在 `0411772`，默认分支仍是 `main`，push `master` 后要确认 GitHub 上默认分支和可见性
- push `master` 和 `mvp-0.3.3-real-hardening` tag
- 在 `docs/implementation-status.md` 记录：P1 补样结果、修复前失败样本、clarify-4 漏检作为未关闭风险、`0.3.3` 为本地运行时基线

### 4. D0 设计是否可以评审？

可以进入评审，但评审前不要实施。

评审时重点看：

- 多 workflow 隔离：`workflow_id + message_id` 幂等键、SQLite/Redis 键设计
- 人类队列 Web/IM 接口与 CLI 兼容
- 消息总线/对象存储替换点
- 超时可调度化
- 回滚与权限矩阵
- 迁移兼容：旧工件、审计日志、trace 如何处理
- 真实集成测试进 CI 的门槛：继续手动还是受控 CI
- 公开仓库安全：trace/`raw_output` 不能入库

评审输出应明确：D 实施前置条件、分阶段范围、回滚方案。

### 5. push 完成、D0 评审通过前是否继续禁止 D 实施？

是，继续禁止。进入 D 实施前至少满足：

- `mvp-0.3.3` 已 push，远程基线可见
- 公开仓库安全检查确认无泄露
- `wf-p1-clarify-4` 漏检已修并有测试
- D0 设计评审通过
- 修复后核心/澄清/宽负向再跑一轮确认无漏检
- 若修 clarify-4 产生运行时改动，打 `mvp-0.3.4-real-hardening` 并 push

## 给实现侧的下一步任务书

```text
# 任务：P1 收口 + clarify-4 漏检修复 + D0 评审准备

## 前置状态
- HEAD：bd950cd，tag：mvp-0.3.3-real-hardening，本地未 push
- 远程 origin/master 停在 0411772；公开仓库 LuYao95/test
- P1 补样完成，但 wf-p1-clarify-4 存在“澄清回答不完整但审查 pass”漏检
- D0 仅设计，未实施

## 必须按顺序做

### 1. push 前安全检查并 push
- 确认 .env、artifacts/、logs/、llm_traces/、完整 raw_output、真实用户数据未入库
- 确认公开仓库可见性和默认分支；push master 和 mvp-0.3.3-real-hardening
- 回报 git ls-files 关键检查结果、远程分支和 commit hash
- 若发现泄露，先清理，不要 push

### 2. 修复 clarify-4 漏检（P0）
- 进入编写前校验：每个澄清问题回答必须覆盖问题主题；套话、空回答、答非所问、复合问题漏答拒绝
- 审查规则：已被提问的澄清主题，回答不完整时不得因原文未写而 pass
- 补 FakeLLM 测试：套话拒绝、复合漏答拒绝、完整回答可 pass
- 真实模式重跑澄清路径至少 1 次，确认不再出现套话 pass
- 若改运行时，提交并打 mvp-0.3.4-real-hardening，不移动 0.3.3

### 3. 修复后回归
- pytest 全绿
- 核心、澄清、宽负向各跑至少 1 次真实路径
- 记录最终状态、revision_attempt、首轮 fail 原因、是否误 pass/漏检/升级
- 更新 docs/implementation-status.md 和 p1-stability-result.md

### 4. D0 评审材料
- 提交 docs/d0-phase-d-design.md 供评审
- 明确 D 实施前置条件、分阶段范围、回滚方案、公开仓库安全约束
- 评审通过前不实施多 workflow 并行、Web/IM、Redis/S3、可调度超时

## 禁止
- 不移动旧 tag
- 不把 API Key、raw_output、artifacts、traces 推入公开仓库
- 不在 clarify-4 关闭前进入 D 实施
- 不在 D0 评审通过前开工
```

## 一句话结论

P1 有条件通过，`mvp-0.3.3` 可作为本地运行时基线但需 push 和安全确认；clarify-4 漏检必须先修；D0 可评审但不可实施。

## 请确认

1. 上述整理是否准确复述了你的判定？
2. 是否同意实现侧下一步按该任务书执行，而不是直接进入阶段 D 实施？
3. 任务书第 1 步是否应先 push `0.3.3`，再修 clarify-4；还是先修漏检，再把 `0.3.3` 和后续 `0.3.4` 一起 push？
