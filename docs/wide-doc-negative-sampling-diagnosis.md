# 真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断

日期：2026-12-28  
范围：只对 `examples/sample_doc_wide.md` 做受控真实 LLM 负向路径补样与误 pass 诊断。不改状态机、消息信封、Agent Schema、审查 prompt 或审查标准。

绑定提交：`9e88bc4f80d2b37b38cd27641f9fc6577f772436`  
开工基线：`mvp-0.3.15-core-pass-stability-close` / `fea019d`  
样本目录：本地 `logs/wide_doc_sampling/`，不入库。  
`9e88bc4` 相对 `fea019d` 只新增验收标准文档，运行时未变。

## 样本结果

| 样本 | workflow_id | 开始时间 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|---|---|
| 1 | `wf-wide-doc-sample-1` | 2026-12-28T02:38:18Z | COMPLETED | partial | fail | resolve | 3 |
| 2 | `wf-wide-doc-sample-2` | 2026-12-28T02:39:45Z | COMPLETED | partial | null | resolve | 0 |
| 3 | `wf-wide-doc-sample-3` | 2026-12-28T02:40:15Z | COMPLETED | partial | fail | resolve | 3 |

3 次都到达 `COMPLETED`。没有任何一次出现 `verdict=pass` 且最终 `approve`。  
这只能记为本次 3 个样本，不能写成质量合格，也不能写成长期稳定 fail。

## 误 pass 风险

本次 3 次都没有 `verdict=pass`，因此没有触发 P0 误 pass 停样条件。

- 样本 1、3 的三轮用例审查都是 `fail`
- 样本 2 没有进入用例审查，最终 `verdict=null`
- 漏检没有独立金标准，三次都是 `determinable=false`、`value=null`
- 未观察到审查把宽文档判成 pass；但这不等于证明以后不会误 pass

样本 1、3 的报表把 `false_reject` 记为 `determinable=true`、`value=true`，原因是 `verdict=fail` 且升级裁决 `resolve`。这是脚本化升级闭环的统计口径，不能单独写成审查误拒。

## 首轮 fail 原因

样本 1 首轮 fail，随后修订 3 次仍 fail，最终因修订次数用尽升级 `resolve`。首轮原因分类：

- `missing_case`：未覆盖禁用/未激活账号失败计数、锁定与恢复清零
- `missing_case`：未覆盖多端并发会话与重复登录失效范围
- `missing_case`：未覆盖邮箱格式非法及格式非法请求不改变锁定状态
- `missing_case`：非法回跳目标覆盖不足
- `missing_case`：未覆盖不存在路径、静态资源与公开 API
- `missing_case`：未验证失败提示的输入框保留/清空和内联展示位置
- `missing_case`：未验证会话过期后清除 Cookie
- `weak_case`：锁定期间错误密码不增加计数覆盖不足
- `case`：不计失败次数、标题与步骤、锁定时间基准、解锁后计数、非法回跳原因不可区分
- `requirement`：多项文档写明的验收标准没有对应可执行用例

样本 3 首轮 fail，随后修订 3 次仍 fail，最终因修订次数用尽升级 `resolve`。首轮原因分类与样本 1 同类，仍集中在宽文档范围内未覆盖的验收标准、不可判定步骤和内部不一致。

样本 2 没有首轮用例审查 fail。需求审查首次输出因额外字段 `review_id_note` 被 Schema 拒绝，重试后通过，`overall_status=partial`。随后用例编写两次都因长度标注与实际字符串不一致被拒绝：`TC-002: claimed length 9 does not match actual length 8 for Passw0rd`。编写输出无效后升级，人工 `resolve`。该样本停在编写校验，没有进入用例审查。

## 诊断

1. 上次真实集成中，宽文档最终 `fail → resolve`，`revision_attempt=1`。本次样本 1、3 都是三轮 fail 后升级 `resolve`，说明宽文档真实模式仍会 fail，但修订轮次会波动。
2. 样本 2 说明编写长度一致性门禁仍会拦截事实错误；拦截后走升级，而不是误 pass。
3. 三次需求审查都是 `partial`，不是 `clear`。宽文档可继续编写，但仍有非阻塞问题。
4. 漏检没有独立金标准，不能把“未发现漏检”写成质量合格。
5. 未观察到事实错误被审查放过并最终 pass；样本 2 的长度错误在编写校验阶段被拦住。这不等于证明审查永远不会漏检。

## 是否接受为已知限制

接受以下已知限制，不改审查标准：

- 宽文档真实模式可以三轮 fail 后升级，也可以在编写校验失败后直接升级
- 上次出现的 `fail → resolve` 且 `revision_attempt=1` 仍是真实模型波动样本
- 3 次补样不能外推为长期稳定 fail，也不能外推为以后不会误 pass
- 本项不是功能改造，也不改变审查标准

## 默认测试

默认 `pytest tests/ -v -rs`：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 不能写成

- 宽文档负向路径已稳定验证
- 质量合格
- 以后不会误 pass
- 真实 LLM 集成测试已完成
- 默认 CI 已覆盖真实闭环
