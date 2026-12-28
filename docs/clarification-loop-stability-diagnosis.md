# 真实 LLM 澄清闭环稳定性补样与失败诊断

日期：2026-12-28  
范围：只对 `examples/sample_doc.md` 做受控真实 LLM 澄清闭环补样与诊断。不改状态机、消息信封、Agent Schema、审查 prompt 或审查标准。

绑定提交：`b62f46a83221116f359645351c47a7ea21724b9d`  
开工基线：`mvp-0.3.17-wide-doc-negative-sampling-close` / `cc80307`  
样本目录：本地 `logs/clarification_loop_stability/`，不入库。  
`b62f46a` 相对 `cc80307` 只新增验收标准文档，运行时未变。

## 样本结果

| 样本 | workflow_id | 开始时间 | state | req_review_status | 澄清 | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|---|---|---|
| 1 | `wf-clarify-loop-sample-1` | 2026-12-28T03:04:56Z | COMPLETED | blocked | 是 | pass | approve | 1 |
| 2 | `wf-clarify-loop-sample-2` | 2026-12-28T03:05:34Z | COMPLETED | blocked | 是 | pass | approve | 1 |
| 3 | `wf-clarify-loop-sample-3` | 2026-12-28T03:06:10Z | COMPLETED | blocked | 是 | fail | resolve | 3 |

3 次都到达 `COMPLETED`，需求审查都是 `blocked`，都进入澄清，审查首轮 fail 原因都引用了澄清结论。  
这只能记为本次 3 个样本，不能写成稳定质量结论，也不能写成质量合格。

## 澄清路径

三次都走出：

`blocked → clarification.requested → clarification.provided → 用例编写 → 审查`

- 三次都写出 `clarification/cr-001.json`
- 三次首轮用例审查 fail 原因都明确引用澄清结论，说明审查看到了澄清结果
- 样本 2、3 的需求审查首次输出因 `major_count must equal major issue count` 被拒绝，重试后通过
- 人类澄清使用测试专用 `ScriptedHumanGateway`

## 首轮 fail 原因

样本 1 首轮 fail，修订 1 次后 pass，最终 `approve`。首轮原因分类：

- `missing_case`：未验证锁定期间失败不计入失败次数
- `missing_case`：邮箱非法格式覆盖不足
- `case`：锁定时长标题与步骤、锁定起点、会话过期步骤衔接不清
- `requirement`：澄清结论中的锁定不计次和邮箱格式未充分覆盖

样本 2 首轮 fail，修订 1 次后 pass，最终 `approve`。首轮原因分类：

- `missing_case`：未验证规范化邮箱不同书写形式共享失败计数
- `missing_case`：未验证锁定期间失败不增加计数
- `case`：预期步骤编号与实际步骤不一致；非法输入不计次不可判定
- `requirement`：澄清结论要求的共享计数和锁定不计次缺少可执行验证

样本 3 首轮 fail，随后修订 3 次仍 fail，最终因修订次数用尽升级 `resolve`。三轮审查都是 `fail`。首轮原因分类：

- `weak_case`：未验证规范化邮箱共享失败计数
- `weak_case`：未验证锁定期间失败不增加计数
- `case`：不计次不可判定、锁定标题未验证到期解锁、不延长锁定不可判定、会话过期前置条件缺失
- `requirement`：澄清结论中的共享计数和锁定不计次未覆盖

## 诊断

1. 上次真实集成中，澄清路径最终 `pass → approve`，`revision_attempt=0`。本次样本 1、2 也最终 pass，但都先首轮 fail 再修订 1 次，说明澄清后仍可能首轮 fail。
2. 样本 3 澄清后三轮审查仍 fail，最终 `resolve`。澄清闭环可以完成人工介入，但不保证最终 pass。
3. 三次都先 `blocked` 再澄清，没有跳过澄清直接编写。
4. 漏检没有独立金标准，三次都是 `determinable=false`、`value=null`。不能把“未发现漏检”写成质量合格。
5. 样本 1、2 的 `false_pass` 为 `determinable=true`、`value=false`，只说明本次最终验收是 `approve`，不能外推为质量合格。
6. 样本 3 的 `false_reject` 为 `determinable=true`、`value=true`，原因是 `verdict=fail` 且升级裁决 `resolve`。这是脚本化升级闭环的统计口径，不能单独写成审查误拒。
7. 未观察到事实错误被审查放过并最终 pass；但这不等于证明没有漏检。

## 是否接受为已知限制

接受以下已知限制，不改审查标准：

- 澄清闭环真实模式可以首轮 fail 后修订再 pass，也可以澄清后三轮 fail 再升级 `resolve`
- 上次出现的澄清后直接 pass 仍是真实模型波动样本
- 3 次补样不能外推为长期稳定 pass
- `--auto-human` / `ScriptedHumanGateway` 的澄清质量不等于人工澄清
- 本项不是功能改造，也不改变审查标准

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 不能写成

- 澄清闭环已稳定验证
- 3 次都 pass
- 质量合格
- 真实 LLM 集成测试已完成
- 默认 CI 已覆盖真实闭环
