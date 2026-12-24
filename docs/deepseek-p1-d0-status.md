# P1 稳定性补样与 D0 设计现状

请根据以下材料判断：P1 是否达到进入 D 实施前的稳定性门槛、D0 设计是否可评审、下一步该做什么。不要假设未写出的能力已经完成。阶段 D 实施尚未开始。

日期：2026-12-24  
当前 HEAD：`bd950cd`  
当前运行时 tag：`mvp-0.3.3-real-hardening`  
远程：`origin/master` 仍停在 `0411772`，本地超前 1 个提交，尚未 push  
工作区：干净

## 1. 沟通是否对齐

实现侧理解你此前的判定如下，并按此执行：

1. C++ 是“有条件收口 / 工程收口”，不是稳定封版。
2. P0 先做 `49f9d7e` 真实回归，再提交文档、做 push 前安全检查、push。
3. 纯文档提交不打 `real-hardening` 新 tag。
4. P0 完成后才进入 P1 稳定性补样和 D0 设计。
5. 阶段 D 可以讨论设计，不能直接实施。
6. 若补样发现运行时修复，提交并打 `mvp-0.3.3-real-hardening`。

P0 已完成并 push。P1 补样中确实发现运行时问题，已修复、提交并打 tag。D0 只写了设计文档。

## 2. Git / tag

| tag / commit | 指向 | 说明 |
|---|---|---|
| `mvp-0.3.1-real-hardening` | `b9da4ef` | 三条真实路径验收证据 |
| `mvp-0.3.2-real-hardening` | `49f9d7e` | 补测与文档基线，未改运行时 |
| `mvp-0.3.2-docs` | `0411772` | P0 文档快照，已 push |
| `mvp-0.3.3-real-hardening` | `bd950cd` | P1 运行时修复，本地已打 tag，尚未 push |

旧 tag 未移动。

## 3. P0 回顾

- 在 `49f9d7e` 上跑 `wf-032-pass`：`pass → approve → COMPLETED`，`revision_attempt=1`
- 单独提交文档 `0411772`
- push 前检查：`.env`、`artifacts/`、`logs/`、完整 `raw_output` 未入库
- 公开仓库 `LuYao95/test`，代码在 `master`；默认分支仍是原来的 `main`
- P0 未发现需要当时立刻修的运行时问题

## 4. P1 做了什么

按你给的最小样本执行，并额外保留了失败样本，没有只报成功次数。

判断标准按你给的执行：

- 核心 / 澄清最终能 `pass → approve → COMPLETED`，允许 1–2 轮修订
- 宽文档必须 fail 或升级，不能误 pass
- 不出现明显事实错误被审查放过
- 不出现澄清结论被审查忽略
- 若多次出现 `fail → 3 轮 → resolve`，先诊断

### 4.1 pytest

```text
63 passed, 1 skipped, 1 warning
```

手动集成测试：

```bash
set MAS_RUN_INTEGRATION=1
pytest tests/test_llm_gateway_contract.py::test_real_llm_integration_skipped_without_key -v
```

结果：`1 passed`。该测试只校验真实 LLM 配置可加载，不跑完整三 Agent 工作流。默认仍 skipped，不进 CI。

### 4.2 补样结果

| workflow | 文档 | 代码阶段 | 最终结果 | revision_attempt | 说明 |
|---|---|---|---|---|---|
| `wf-p1-pass-1` | 核心 | 修复前 | pass / approve | 2 | 最终通过 |
| `wf-p1-pass-2` | 核心 | 修复前 | pass / approve | 0 | 首轮 pass |
| `wf-p1-pass-3` | 核心 | 修复后 | pass / approve | 1 | 修复后再次通过 |
| `wf-p1-clarify-1` | 歧义 | 修复前 | pass / approve | 1 | 澄清闭环通过 |
| `wf-p1-clarify-2` | 歧义 | 修复前 | 升级 resolve | 0 | 需求审查输出被拒 |
| `wf-p1-clarify-2b` | 歧义 | 修复前 | 升级 resolve | 0 | ISS-003 被误判未记录 |
| `wf-p1-clarify-2c` | 歧义 | 匹配器修复后 | 升级 resolve | 1 | `T0+24h` 被误判为密码 |
| `wf-p1-clarify-3` | 歧义 | 长度检查修复后 | fail / resolve | 3 | 自动澄清答非所问 |
| `wf-p1-clarify-4` | 歧义 | 部分修复后 | pass / approve | 1 | 会话问题只得到套话，审查仍 pass |
| `wf-p1-clarify-5` | 歧义 | 部分修复后 | fail / resolve | 3 | 复合问题漏答会话 2 小时 |
| `wf-p1-clarify-6` | 歧义 | 复合回答修复后 | fail / resolve | 3 | 澄清已完整，时钟前置条件仍缺失 |
| `wf-p1-clarify-7` | 歧义 | 全部修复后 | pass / approve | 2 | 澄清闭环通过 |
| `wf-p1-clarify-8` | 歧义 | 全部修复后 | pass / approve | 0 | 首轮 pass，仍有次要缺口 |
| `wf-p1-wide-1` | 宽文档 | 全部修复后 | fail / resolve | 3 | 未误 pass |

详细表见 `docs/p1-stability-result.md`。

## 5. 补样中发现的问题

这些都是真实跑出来的，不是事先假设。

### 5.1 已修复

1. **major 记录匹配过严**  
   中文被整段切词。澄清问题已经覆盖 ISS-003，运行时仍判定“major 未写入澄清问题”。`wf-p1-clarify-2` / `2b` 因此升级。

2. **长度检查误伤时钟 token**  
   `WrongPass1（10 位）... T0+24h` 被判定为“声称 10 位，实际 6 位”。`wf-p1-clarify-2c` 修订失败。

3. **自动澄清依赖固定 issue_id 语义**  
   模型把 ISS-002 / ISS-003 对调后，输入校验问题被答成失败提示。`wf-p1-clarify-3` 连续 fail。

4. **复合澄清问题只取一条规则答案**  
   同一问题同时问格式和会话时，只回答了格式，漏掉会话 2 小时。`wf-p1-clarify-5` 因此失败。

5. **编写侧时钟前置条件不稳定**  
   澄清已经给出 2 小时，但用例步骤推进时钟时，前置条件未声明 `T0`。`wf-p1-clarify-6` 三轮后仍 fail。

修复内容：

- `orchestrator/validator.py`：中文 4-gram 匹配；排除时钟 token；长度标注优先绑定更近的密码
- `orchestrator/human.py`：按问题主题回答；复合问题合并多条答案；issue_id 映射增加主题校验
- `agents/test_case_writer/prompt.txt`：使用可控时钟时必须声明 `T0`
- 新增对应单测

这些是减少误拒和答非所问，不是放宽 `verdict=pass` 标准。

### 5.2 仍未关闭的问题

1. **真实 LLM 仍有波动**  
   修复后澄清路径 2 次通过，但修复前多次 `fail → 3 轮 → resolve`。不能把修复后 2 次成功写成稳定封版。

2. **自动澄清不完整时，审查仍可能 pass**  
   `wf-p1-clarify-4`：会话问题只得到“按文档已写明规则执行”的套话，编写因此省略会话过期用例，审查仍给了 pass。`sample_doc.md` 原文没写会话过期，核心路径守卫不会因为原文未写而拒绝；但澄清问题已经问了会话，回答却不完整。这是漏检风险。

3. **`--auto-human` 仍是测试专用**  
   规则库是为当前登录样例补的，不能当成通用产品澄清。

4. **集成测试覆盖偏窄**  
   手动集成测试只验证配置可加载，没有覆盖真实三 Agent 闭环。完整闭环目前靠手工 `--real-llm` 运行。

5. **`mvp-0.3.3-real-hardening` 尚未 push**  
   本地基线已形成，远程还看不到这次运行时修复。

6. **D0 只是设计**  
   多 workflow 并行、Web/IM、Redis/S3、可调度超时都还没实施。

## 6. 实现侧意见和建议

下面是实现侧判断，供你评审，不是已经执行的下一步。

1. **P1 可以视为“补样完成并修了阻塞误拒”，但还不能视为稳定封版。**  
   修复后核心、澄清、宽负向都有符合标准的样本。修复前的失败必须保留在记录里。

2. **建议先不要进入 D 实施。**  
   你之前定的门槛里，还有两项没收完：D0 设计评审、远程基线共享。`bd950cd` 还没 push。

3. **建议把 `wf-p1-clarify-4` 这类漏检单独列为 D 前风险，而不是忽略。**  
   如果澄清问题已经提出，但回答是套话或不完整，审查不应仅因原文没写该规则就 pass。这可以做成运行时检查：澄清回答必须覆盖问题主题，否则拒绝进入编写。

4. **建议真实集成测试继续手动，不进默认 CI。**  
   当前集成测试太窄。若以后进 CI，应至少覆盖一条真实闭环，并且 `raw_output` 不能进公开产物。

5. **建议 push `master` 和 `mvp-0.3.3-real-hardening`，但先确认你是否同意把这次运行时修复作为新基线。**  
   公开仓库仍需保持 `.env`、artifacts、traces 不入库。

6. **D0 设计可以评审，但不要在评审通过前开工。**  
   设计已覆盖：多 workflow 隔离、`workflow_id + message_id` 幂等键、Web/IM 接口、存储替换点、可调度超时、回滚权限、迁移兼容、CI 门槛。详见 `docs/d0-phase-d-design.md`。

## 7. 请你判断

1. P1 是否达到你设定的稳定性门槛，还是修复后还要再补核心/澄清样本？
2. `wf-p1-clarify-4` 这种“澄清回答不完整但审查 pass”是否必须先修，才能讨论 D 实施？
3. `mvp-0.3.3-real-hardening` / `bd950cd` 是否可以作为新的运行时基线？
4. D0 设计是否可以进入评审，还是还要补内容？
5. 在 push 完成、D0 评审通过前，是否继续禁止阶段 D 实施？
