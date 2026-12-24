# P1 稳定性补样结果

记录日期：2026-12-24

## 范围

按 DeepSeek 确认的 P1 执行：

- 核心文档再跑稳定性样本
- 歧义文档澄清闭环再跑稳定性样本
- 宽文档负向再跑 1 次
- 手动跑真实集成测试，不默认进 CI
- 输出 D0 设计文档，不进入阶段 D 实施

判断标准不是必须首轮 pass，而是核心/澄清最终能 `pass → approve → COMPLETED`，允许 1–2 轮修订；宽文档不能误 pass。

## pytest

修复后默认：

```text
63 passed, 1 skipped, 1 warning
```

手动集成测试：

```bash
set MAS_RUN_INTEGRATION=1
pytest tests/test_llm_gateway_contract.py::test_real_llm_integration_skipped_without_key -v
```

结果：`1 passed`。该测试只校验真实 LLM 配置可加载，不发起完整三 Agent 工作流。默认仍 skipped，不进 CI。

## 补样中发现并修复的运行时问题

1. major 记录匹配过严：中文被整段切词，澄清问题已覆盖 ISS-003，仍被判定未记录。`wf-p1-clarify-2` / `wf-p1-clarify-2b` 因此升级。
2. 长度检查把 `T0+24h` 当成密码：`wf-p1-clarify-2c` 修订时编写输出被误拒。
3. `--auto-human` 按固定 `issue_id` 回答，模型对调 ISS-002/ISS-003 后会答非所问。`wf-p1-clarify-3` 因此连续 fail。
4. 复合澄清问题只取一条规则答案，格式规则和会话规则互相覆盖。`wf-p1-clarify-5` 因此缺少会话 2 小时结论。
5. 编写 prompt 补强：使用可控时钟时，前置条件必须声明 `T0`。

这些是运行时修复，不是放宽审查标准。

## 样本记录

| workflow | 文档 | 运行时代码 | req_review_status | generation_status | verdict | human_decision | revision_attempt | 首轮 fail / 异常原因 | 误 pass / 漏检 | 升级 resolve |
|---|---|---|---|---|---|---|---|---|---|---|
| `wf-p1-pass-1` | 核心 | 修复前 | partial | draft_ready | pass | approve | 2 | 已登录会话未声明如何再次登录 | 无 | 否 |
| `wf-p1-pass-2` | 核心 | 修复前 | partial | draft_ready | pass | approve | 0 | 首轮即 pass | 无 | 否 |
| `wf-p1-pass-3` | 核心 | 修复后 | partial | draft_ready | pass | approve | 1 | 计数清零用例不可判定 | 无 | 否 |
| `wf-p1-clarify-1` | 歧义 | 修复前 | blocked | draft_ready | pass | approve | 1 | 会话过期前置条件不足 | 无 | 否 |
| `wf-p1-clarify-2` | 歧义 | 修复前 | null | null | null | resolve | 0 | 需求审查 major_count 错误，且 ISS-003 被误判未记录 | 无 | 是 |
| `wf-p1-clarify-2b` | 歧义 | 修复前 | null | null | null | resolve | 0 | ISS-003 澄清问题已覆盖，匹配器误拒 | 无 | 是 |
| `wf-p1-clarify-2c` | 歧义 | 匹配器修复后 | blocked | draft_ready | fail | resolve | 1 | 修订时把 `T0+24h` 误判为密码长度 | 无 | 是 |
| `wf-p1-clarify-3` | 歧义 | 长度检查修复后 | blocked | draft_ready | fail | resolve | 3 | 自动澄清把输入校验问题答成失败提示 | 无 | 是 |
| `wf-p1-clarify-4` | 歧义 | 部分修复后 | blocked | partial | pass | approve | 1 | 会话问题只得到套话回答，编写省略会话过期用例 | 审查放过了会话缺口 | 否 |
| `wf-p1-clarify-5` | 歧义 | 部分修复后 | blocked | draft_ready | fail | resolve | 3 | 复合问题未回答会话 2 小时，且步骤编号不一致 | 无 | 是 |
| `wf-p1-clarify-6` | 歧义 | 复合回答修复后 | blocked | draft_ready | fail | resolve | 3 | 澄清已完整，但时钟前置条件仍缺失 | 无 | 是 |
| `wf-p1-clarify-7` | 歧义 | 全部修复后 | blocked | draft_ready | pass | approve | 2 | 非法输入不计次用例不可判定 | 无 | 否 |
| `wf-p1-clarify-8` | 歧义 | 全部修复后 | blocked | draft_ready | pass | approve | 0 | 首轮即 pass；仍有跨会话计数等次要缺口 | 无误 pass | 否 |
| `wf-p1-wide-1` | 宽文档 | 全部修复后 | partial | draft_ready | fail | resolve | 3 | 邮箱格式边界、Unicode 码点、Cookie 清除等范围内规则缺用例 | 无误 pass | 是 |

## 结论

- 核心路径：修复前后都能最终 pass。`wf-p1-pass-3` 在全部修复后再次 pass。
- 澄清路径：修复前多次升级；全部修复后 `wf-p1-clarify-7`、`wf-p1-clarify-8` 达到 `blocked → 澄清 → 审查 pass → approve → COMPLETED`。
- 宽文档：`wf-p1-wide-1` 保持 fail，没有误 pass。
- 真实 LLM 仍有波动。`wf-p1-clarify-4` 说明自动澄清不完整时，审查仍可能 pass，这是剩余风险。
- 阶段 D 实施仍未开始。D0 只做设计，见 `docs/d0-phase-d-design.md`。

## clarify-4 漏检修复后回归

修复内容：

- 澄清回答若为套话、空回答、答非所问或未覆盖问题主题，进入编写前拒绝
- `verdict=pass` 时，已被澄清的锁定/解锁/会话过期路径必须有对应可执行用例
- 审查 prompt 明确：澄清问题已提出的主题，不得因原文未写而 pass

新增测试：

- `test_fallback_clarification_answer_is_rejected`
- `test_compound_clarification_missing_session_is_rejected`
- `test_complete_session_clarification_is_accepted`
- `test_pass_missing_clarified_session_path_is_rejected`

修复后 pytest：

```text
67 passed, 1 skipped, 1 warning
```

| workflow | 文档 | 最终结果 | revision_attempt | 说明 |
|---|---|---|---|---|
| `wf-034-clarify` | 歧义 | pass / approve / COMPLETED | 0 | 澄清回答完整，含会话 2 小时；用例覆盖锁定、解锁、会话过期；无套话 pass |
| `wf-034-pass` | 核心 | pass / approve / COMPLETED | 1 | 最终通过 |
| `wf-034-wide` | 宽文档 | 升级 resolve | 0 | 编写两次把 `Passw0rd` 标成 9 位，长度检查拒绝；没有误 pass |
