# 阶段 C+ 当前情况说明

请根据以下材料判断：C+ 是否通过、真实 pass 是否算有效走通、下一步该做什么。不要假设未写出的能力已经完成。

## 1. 系统是什么

产品文档审查与测试用例生成多智能体协作系统：

- 1 个编排器 + 3 个角色 Agent
  - `requirement_reviewer`：审查产品文档，输出 `overall_status`
  - `test_case_writer`：编写测试用例，输出 `generation_status`
  - `test_case_reviewer`：审查测试用例，输出 `verdict`
- Agent 不直连，只通过编排器、结构化消息和共享工件协作
- 编排器只读封闭字段：`overall_status` / `generation_status` / `verdict` / 人类 `decision`
- 人类只介入：阻塞澄清、最终验收、异常裁决
- 默认 Mock；配置 `.env` 后可用 `--real-llm` 调用 `deepseek-chat`

## 2. 上次你给出的 C+ 任务

上次判定：阶段 C 有条件通过，进入 C+。C+ 要求在不改 Schema 字段语义、不改状态机转换的前提下：

1. 提交阶段 C 改动并打 `mvp-0.3-conditional`
2. 修复 `--auto-human` 答非所问
3. 让审查 Agent 看到澄清结论
4. 编写 Agent 区分已澄清结论与未验证假设
5. 明确需求审查 blocker/major/minor 分级边界
6. 收紧 `sample_doc_pass.md`，真实模式走通 `pass → approve → COMPLETED`
7. 走通后再打 `mvp-0.3-real-hardening`

禁止：放宽 Schema、降低审查标准、上 Redis/S3/Web/A2A/MCP。

## 3. 相对 C+ 任务书，实际做了什么

### 已完成

- `--auto-human` 不再用宽泛关键词把“失败计数/跨会话”答成 `/home` 会话
- 答非所问、空回答、多问题同一套话会被拒绝，不进入编写
- 审查 Agent 现在能看到 `clarification_notes`、`clarification_ref`、`assumptions_ref`
- 编写 Agent prompt 要求：已澄清结论不得再写入假设；未澄清假设继续标记
- 需求审查 prompt 明确了 blocker/major/minor 边界：实现级细节默认 major/minor，核心口径已写明时不得 `blocked`
- Schema 字段名、枚举、required 未改
- 状态机转换未改
- `coverage_matrix` / `return_items` 校验未放宽

### 后来又做了、且超出原 C+ “只做分级边界和澄清可见性”的改动

真实 pass 连续失败后，又做了这些收口：

1. 编写 Agent 首轮只写 6 到 10 条核心用例，避免 JSON 截断
2. 网关增加 `max_tokens=8192`；JSON 截断时重试要求缩短输出
3. 用例审查 prompt 增加：核心路径可执行且可判定时，次要覆盖缺口不单独 `fail`；文档写明“本次不包含”的能力不因缺用例而 `fail`
4. `sample_doc_pass.md` 从“尽量写全协议细节”改成“核心登录流”，并明确本次不包含多端会话、账号禁用、回跳参数、Cookie 属性细节

这些改动没有改 Schema，但改了 prompt 判定口径，也缩小了 pass 路径示例文档的范围。请判断这是否仍算 C+ 允许的收口，还是已经降低了审查标准。

### 未完成

- git 仍只有一次初始提交 `f910ddc`
- 阶段 C / C+ 改动尚未提交
- 未打 `mvp-0.3-conditional`
- 未打 `mvp-0.3-real-hardening`
- `--auto-human` 仍是关键词匹配，不是按 `issue_id` 的完整问答表；只是加了答非所问拒绝
- 没有为“实现级细节不单独 blocked”补独立 FakeLLM 分级测试

## 4. 验收结果

### pytest

```text
33 passed, 1 skipped, 1 warning
```

跳过项是默认关闭的真实 API 集成测试。

### 真实运行 1：文档仍偏宽

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-real-pass-path-final
```

```json
{
  "workflow_id": "wf-real-pass-path-final",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

这一轮已经解决：

- 编写 JSON 截断
- 需求审查过度 `blocked`

但仍失败：文档还列出多端会话、回跳参数、Cookie 属性、账号恢复等规则。编写被限制在 12 条以内，审查连续 3 轮要求补齐次要覆盖，最终升级人工 `resolve`。

### 真实运行 2：核心登录流文档

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-real-pass-path-final-v2
```

```json
{
  "workflow_id": "wf-real-pass-path-final-v2",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 0
}
```

实际路径：

```text
需求审查 partial
→ 用例编写 draft_ready
→ 审查 pass
→ AWAITING_FINAL_ACCEPTANCE
→ approve
→ COMPLETED
```

三次真实调用均为 `deepseek-chat`，`validation_result=passed`，`retry_count=0`。

需求审查：`blocking_count=0`，`major_count=4`，`minor_count=2`。本轮没有进入人工澄清。

编写产出 10 条用例：成功登录、邮箱规范化、失败提示、非法输入、锁定、锁定不延长、到期解锁、会话过期、登录前回跳首页、已登录访问登录页。

审查 `verdict=pass`，`coverage_matrix` 覆盖 `REQ-001`，`defects=[]`，`return_items=[]`。`gaps` 只记录两条次要弱点：解锁后再锁一次的边界略弱；密码长度 8/32 合法边界未覆盖。

## 5. 当前示例文档范围

`examples/sample_doc_pass.md` 现在只覆盖：

- 邮箱密码登录
- 失败提示与 5 次锁定 15 分钟
- 锁定到期解锁
- 2 小时会话过期
- 登录前访问 `/home`、已登录访问 `/login`

明确不包含：记住我、退出登录、密码找回、多端会话、账号禁用或未激活、回跳参数、Cookie 属性细节。

## 6. 需要你判断的风险

1. 真实 `pass` 是在缩小文档范围、限制编写用例数量、并让审查聚焦核心路径之后才走通的。这算有效收口，还是审查标准被放宽了？
2. 需求审查仍给出 `partial` 和 4 个 major 细节问题，例如邮箱字符集、密码长度计数口径、第 5 次失败后的锁定起算点。这些没有阻塞编写，但是否说明文档仍不够硬？
3. 用例 `TC-004` 把 `Passw0rd!Passw0rd!Passw0rd!Passw0rd!` 标成“长度 33 的密码”，实际更长。审查没有因此 fail。这是否说明本轮 pass 的用例质量仍不够严？
4. 本轮没有触发澄清，所以“审查能看到澄清结论”只在代码和单测里验证了，没有在这次真实 pass 路径里再次验证。
5. `--auto-human` 仍是关键词匹配，不是 `issue_id` 映射。
6. git 未提交、tag 未打。按你上次要求，未提交前不应视为 C+ 完全收口。

## 7. 请你回答

1. C+ 现在算通过、有条件通过，还是未通过？
2. `wf-real-pass-path-final-v2` 的真实 pass 是否可以接受？
3. 如果还不能打 `mvp-0.3-real-hardening`，下一步必须补哪几项？
4. 现在能不能进入阶段 D，还是必须先提交、补测试、再收紧文档/审查口径？
