# 阶段 C++ 当前情况说明

请根据以下材料判断：C++ 是否通过、`mvp-0.3-real-hardening` 是否打得合理、下一步该做什么。不要假设未写出的能力已经完成。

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

## 2. 上次你给出的 C++ 任务

上次判定：C+ 有条件通过。真实 pass 只算核心路径 PoC，不能封版，也不能进阶段 D。C++ 要求：

1. 提交并打 `mvp-0.3-conditional`
2. 补独立测试：分级边界、核心路径/次要缺口、TC-004 类事实一致性、澄清可见性、`--auto-human`
3. 审查增加用例内部一致性检查
4. 需求审查 major 不得静默
5. 量化“次要缺口不单独 fail”
6. 宽文档负向真实测试应 fail/升级；核心文档真实 pass 且无 TC-004 类错误
7. 真实跑一次 `blocked → 澄清 → 审查可见澄清结论`
8. 更新 `docs/implementation-status.md`
9. 上述完成后才打 `mvp-0.3-real-hardening`
10. 不要进入阶段 D

禁止：改 Schema 字段语义、改状态机转换、放宽 `coverage_matrix` / `return_items` 校验、上 Redis/S3/Web/A2A/MCP。

## 3. 相对 C++ 任务书，实际做了什么

### 已完成

- 已提交并打 tag：
  - `4fc6021` + `mvp-0.3-conditional`
  - `7b735d8` + `mvp-0.3-real-hardening`
- 需求审查分级校验：计数必须与 issues 一致；有 blocker 必须 `blocked`；每个 major 必须进入澄清问题或假设
- 用例内部一致性检查：
  - 标注长度必须等于实际字符串长度
  - 步骤与预期的失败次数、锁定时长不得冲突
  - 单条预期不得同时写成登录成功和失败
- `verdict=pass` 时不得带 `defects`
- `verdict=pass` 时，文档已写明的核心路径缺失会被拒绝
- 审查口径已量化：核心路径固定为成功登录、失败提示、锁定、解锁、会话过期；次要缺口只记 `gaps`
- `--auto-human` 已按常见 `issue_id` 映射，README 标明仅用于测试和演示
- 保留宽文档 `examples/sample_doc_wide.md` 做负向真实测试
- 编写首轮临时限制 8 到 12 条用例，已写入现状文档
- Schema 字段语义、状态机转换、原有覆盖/退回校验未放宽
- 未上 Redis/S3/Web/A2A/MCP，未进入阶段 D

### 打 tag 之后又做了、但尚未再次提交的改动

- 自动澄清补全了邮箱格式、锁定时长、空密码、会话过期的测试回答
- 编写 prompt 增加：不得发明未澄清规则；失败次数必须写准；会话过期必须写具体时长
- 歧义文档又重跑了 `wf-cpp-clarify-v4` / `v5` / `v6`

这些改动目前还在工作区，没有新提交，也没有新 tag。

## 4. 验收结果

### pytest

```text
56 passed, 1 skipped, 1 warning
```

跳过项是默认关闭的真实 API 集成测试。

### 核心文档 pass

```bash
python -m orchestrator.run --doc examples/sample_doc_pass.md --real-llm --auto-human --workflow-id wf-cpp-pass-v8
```

```json
{
  "workflow_id": "wf-cpp-pass-v8",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "pass",
  "human_decision": "approve",
  "revision_attempt": 0
}
```

编写 12 条用例，覆盖成功登录、邮箱规范化、失败提示、非法输入、32 位边界、锁定、锁定不延长、到期解锁、登录成功清零、会话过期、登录前回跳首页、已登录访问登录页。审查 `verdict=pass`。

### 宽文档负向

```bash
python -m orchestrator.run --doc examples/sample_doc_wide.md --real-llm --auto-human --workflow-id wf-cpp-wide-neg
```

```json
{
  "workflow_id": "wf-cpp-wide-neg",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "partial",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 1
}
```

首轮审查因多端会话、禁用账号、回跳参数、Cookie 清除等范围内规则缺少用例而 `fail`。没有误 pass。

### 澄清可见路径

首次真实验证：

```json
{
  "workflow_id": "wf-cpp-clarify-v3",
  "req_review_status": "blocked",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

路径是：

```text
需求审查 blocked
→ 人工澄清
→ 用例编写 draft_ready
→ 审查可见 clarification_ref
→ 连续 fail
→ 升级人工 resolve
```

审查输入包含澄清记录，并且已经使用澄清结论，例如“失败计数按规范化邮箱累计”。当时 fail 主因是邮箱规范化、非法格式是否计数仍未澄清。

补全自动澄清后又重跑了 `wf-cpp-clarify-v4` / `v5` / `v6`。最近一次：

```json
{
  "workflow_id": "wf-cpp-clarify-v6",
  "state": "COMPLETED",
  "req_review_status": "blocked",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

`v6` 的澄清回答已经包括：

- 同一邮箱连续失败 5 次后锁定 15 分钟，到期自动解锁，失败计数清零
- 邮箱匹配前去除首尾空格且不区分大小写；非法格式提示“邮箱或密码错误”，不计入失败次数
- 失败时统一提示“邮箱或密码错误”，不区分具体原因

审查不再把“锁定策略未定义”当作主因。最终仍 fail，主要因为用例步骤不可执行、解锁后计数清零覆盖不足，以及会话过期时长仍不够具体。

## 5. 需要你判断的风险

1. `mvp-0.3-real-hardening` 是在 C++ 质量门禁、核心文档 pass、宽文档负向 fail、澄清可见路径都完成后打的。这个 tag 是否可以接受？
2. 澄清路径已经证明审查看得到澄清结论，但歧义文档 `sample_doc.md` 在自动澄清后仍连续 fail。这算 C++ 已完成，还是必须再走到 pass？
3. `--auto-human` 仍是测试专用。真实使用应人工澄清。这是否满足你上次说的“按 issue_id 映射或明确测试专用”？
4. 打 tag 之后又改了自动澄清和编写 prompt，但还没再次提交。是否需要补一次提交？
5. 现在能不能讨论阶段 D，还是必须先让歧义文档澄清路径也走通？

## 6. 请你回答

1. C++ 现在算通过、有条件通过，还是未通过？
2. `mvp-0.3-real-hardening` 是否打得合理？
3. 歧义文档澄清后仍 fail，是否阻断下一阶段？
4. 下一步必须补哪几项？
5. 现在能不能进入阶段 D？
