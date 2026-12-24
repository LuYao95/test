# 实现现状

记录日期：2026-12-24

## 当前阶段

阶段 C++ 为**有条件收口 / 工程收口**，不是稳定质量封版。P1 有条件通过。`wf-p1-clarify-4` 漏检已补运行时校验，并完成真实回归。阶段 D 实施尚未开始。

- 真实路径验收证据绑定 `mvp-0.3.1-real-hardening` / `b9da4ef`
- `mvp-0.3.2-real-hardening` / `49f9d7e` 为补测与文档基线
- P1 运行时基线：`bd950cd` / `mvp-0.3.3-real-hardening`
- clarify-4 修复后的运行时基线：`a7bd9a8` / `mvp-0.3.4-real-hardening`
- 默认仍走 Mock；配置 `.env` 后可用 `--real-llm`
- D0 正式结论见 `docs/d0-formal-review-conclusion.md`：D0 收口完成，可进入阶段 D 实施
- GitHub 默认分支已切到 `master`；`main` 仍保留为历史分支
- 宽文档正常 fail 样本已补：`wf-d0-wide-fail`，`generation_status=draft_ready`，`verdict=fail`
- D0 前置项状态表见 `docs/d0-formal-review-conclusion.md`
- 阶段 D 实施尚未开始；D1 优先做多 workflow 隔离和幂等键

## 最近一次 pytest

```text
67 passed, 1 skipped, 1 warning
```

跳过项是默认关闭的真实 API 集成测试。

## clarify-4 修复

- 套话回答、复合问题漏答在进入编写前拒绝
- 澄清已给出的会话/锁定/解锁结论，审查 pass 时必须有对应可执行用例
- 真实重跑 `wf-034-clarify`：`blocked → 澄清 → pass → approve → COMPLETED`，澄清回答含会话 2 小时，用例覆盖会话过期
- 核心文档 `wf-034-pass` 最终 pass
- 宽文档 `wf-034-wide` 因编写长度标注错误升级，没有误 pass

## 文件树与职责

- `agents/*/prompt.txt`、`schema.json`：三角色契约，字段语义未改
- `orchestrator/`：状态机、路由、Schema 校验、澄清完整性检查、幂等、审计、超时调度
- `docs/p1-stability-result.md`：P1 补样与 clarify-4 回归记录
- `docs/d0-phase-d-design.md`：阶段 D0 设计，不含实施

## 已实现 / 未实现

| 项 | 状态 |
|---|---|
| Mock 全链路 | 已实现 |
| 真实 pass / 澄清 / 宽负向 | 已验证 |
| 澄清回答完整性校验 | 已实现 |
| 澄清后核心路径缺失拒绝 pass | 已实现 |
| Redis/S3/Web/A2A/MCP | 未实现 |
| 阶段 D 实施 | 未开始 |

## 已知风险

- `--auto-human` 仍是测试专用
- 真实 LLM 仍有波动
- 宽文档编写仍可能因长度标注错误提前升级
- 阶段 D 的多文档并行、Web 队列、Redis/S3/A2A/MCP 尚未开始
- D0 已收口；阶段 D 尚未实施，D1 先做隔离和幂等键
