# DeepSeek 对 0.3.4 执行证据的评审结论

对应分享：[DeepSeek 回复](https://chat.deepseek.com/share/lwk3l45415fiu1gzt5)  
对应提交材料：`docs/deepseek-034-evidence.md`

日期：2026-12-24  
当前 HEAD：`a7bd9a8`  
当前运行时 tag：`mvp-0.3.4-real-hardening`  
远程 `master`：`a7bd9a8`  
工作区：证据文档尚未提交

说明：实现侧不能直接与 DeepSeek 对话。本文整理 DeepSeek 本轮判定，供转发或作为下一步依据。阶段 D 实施尚未开始。

## 结论

- **clarify-4 的具体漏检可以视为已关闭**，但 P1 仍不是“稳定封版”。证据链完整：套话/空回答/答非所问/复合漏答在进入编写前被拒绝；`verdict=pass` 时已澄清的锁定/解锁/会话路径必须有可执行用例；新增 4 个测试；真实模式 `wf-034-clarify` 首轮 `pass → approve → COMPLETED`，澄清回答完整，未再出现“套话 pass”。
- **`mvp-0.3.4-real-hardening` / `a7bd9a8` 可以作为新的运行时基线**，且已 push 到 `origin/master`，旧 tag 未移动。但有两个仓库卫生项要处理：证据文档尚未提交，工作区不干净；公开仓库默认分支仍是 `main`，代码在 `master`，需要确认或切换默认分支。
- **D0 可以进入评审，评审通过前继续禁止阶段 D 实施。** 当前满足进入评审的条件：`0.3.3` 已 push、clarify-4 已修并有真实回归、`0.3.4` 已打 tag 并 push。D 实施仍不满足：D0 未评审、默认分支/证据文档未收口、宽文档负向这次是“编写校验失败提前升级”而非正常审查 fail，需在评审中记录为覆盖缺口。

## 逐项判断

### 1. clarify-4 是否关闭？

具体漏检关闭。

保留限制：

- 真实 LLM 仍有波动
- `--auto-human` 仍是测试专用
- 只跑了一次真实澄清重跑，不能写成“长期稳定”

### 2. `mvp-0.3.4` 是否可作为新运行时基线？

可以作为新运行时基线。理由：

- tag `mvp-0.3.4-real-hardening` 指向 `a7bd9a8`
- 远程 `master` 也是 `a7bd9a8`
- 修复改了运行时，打 `real-hardening` tag 合理
- `mvp-0.3.3-real-hardening` 仍指向 `bd950cd`，未移动
- docs commit `311a0c3` 纯文档，未打 `real-hardening` 新 tag

但需要补两个卫生动作：

1. **提交证据文档**：当前证据文档写出后未提交，工作区不干净。建议 docs-only commit，不打新 `real-hardening` tag。若 push，远程 `master` 会前进一个 docs commit，但运行时基线仍是 `a7bd9a8`。
2. **处理默认分支**：公开仓库默认分支仍是 `main`，代码在 `master`。这不影响 tag 语义，但会影响别人 clone 默认看到的内容。建议在 D0 评审前确认：切换默认分支到 `master`，或把 `master` 推到 `main`，并在 README 说明。

### 3. D0 是否可以评审？

可以评审，不可实施。评审时要把以下风险写进 D0 结论：

- 宽文档负向 `wf-034-wide` 是编写长度校验失败后提前升级，`generation_status=null`、`verdict=null`。它证明没有误 pass，但没有覆盖“正常宽文档审查 fail”路径。D0 应记录该覆盖缺口，决定是否补一条正常负向样本。
- 真实集成测试仍只校验配置可加载，不覆盖真实三 Agent 闭环；D0 要明确继续手动门禁还是受控 CI。
- `--auto-human` 仍是测试专用、样例特化，不能当通用澄清。
- 公开仓库默认分支、证据文档提交、trace/`raw_output` 不入库的约束要写进 D0。
- 多 workflow 隔离、幂等键、存储替换、可调度超时、回滚权限、迁移兼容、CI 门槛按之前范围评审。

## 下一步

1. 证据文档 docs-only commit，不打新 `real-hardening` tag；工作区保持干净。
2. 确认公开仓库默认分支：切 `master` 或同步 `main`，避免默认看到旧代码。
3. 进入 D0 设计评审，评审输出明确 D 实施前置条件、分阶段范围、回滚方案、覆盖缺口。
4. D0 评审通过前，继续禁止多 workflow 并行、Web/IM、Redis/S3、可调度超时等阶段 D 实施。
5. 若 D0 评审要求补负向样本或真实闭环测试，先补再实施。

## 一句话结论

clarify-4 具体漏检已关闭；`mvp-0.3.4-real-hardening` 可作为新运行时基线；D0 可评审但不可实施，先提交证据文档、处理默认分支，并在 D0 中记录宽文档负向覆盖缺口。
