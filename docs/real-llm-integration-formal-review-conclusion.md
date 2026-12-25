# 真实 LLM 端到端集成测试与受控手动门禁正式评审结论

结论：真实 LLM 端到端集成测试与受控手动门禁本项收口完成。限定范围内有条件通过评审。

> 真实 LLM 端到端集成测试与受控手动门禁已在“显式开关、默认跳过、三 Agent 闭环、脱敏摘要、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内有条件通过评审。该结论不包含默认 CI、Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产监控、生产级权限平台或质量合格结论。本项通过不自动批准下一项开工。

条件：

1. 验收标准先提交：`4b7ee84`
2. 实现提交：`6c3339e`；缺配置测试修复：`0f83f69`
3. 落库前 `HEAD` / `origin/master` 均为 `0f83f69`，写沟通稿前工作区干净；沟通稿按约定不入库并已删除
4. 显式真实闭环已在 `0f83f69` 上执行
5. 最终 HEAD 默认测试：`103 passed, 5 skipped, 1 warning`
6. 本结论落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.12-real-llm-integration`，旧 tag 不移动

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/real-llm-integration-acceptance.md`，提交 `4b7ee84`
- 实现提交：`6c3339e` `test: add gated real LLM closed-loop integration coverage`
- 修复提交：`0f83f69` `test: keep missing LLM key from being restored by dotenv`
- 默认测试：`103 passed, 5 skipped, 1 warning`
- 回滚点：`mvp-0.3.11-human-queue-close` / `3d97a48`
- 功能回滚点：`mvp-0.3.10-human-queue` / `95ebd99`
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 实现未改 `orchestrator/state_machine.py`、`orchestrator/messages.py`、`orchestrator/timeout.py`、`schemas/`、`agents/`

## 本次真实运行结果

`test_real_llm_core_pass_closed_loop` 断言的是 `state == COMPLETED`，并允许 `verdict` 为 `pass` / `fail` / `needs_human`。它不断言 `verdict=pass`。

| 路径 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|
| 澄清闭环 `sample_doc.md` | COMPLETED | blocked | pass | approve | 0 |
| 核心文档 `sample_doc_pass.md` | COMPLETED | partial | fail | resolve | 3 |
| 宽文档 `sample_doc_wide.md` | COMPLETED | partial | fail | resolve | 1 |

- 澄清路径最终 `pass` + `approve`
- 核心文档最终 `fail → resolve`，验证了失败、修订、升级人工闭环，未验证稳定 pass
- 宽文档最终 `fail → resolve`，未误 pass
- 单次真实结果不代表质量合格
- 脱敏摘要不含 API Key、`raw_output`、完整 trace
- 漏检默认不可判定

## 通过范围只覆盖

- 显式 `MAS_RUN_INTEGRATION=1` 下的真实三 Agent 闭环
- 默认 `pytest` 跳过真实集成
- 缺配置清晰报错，不回退 Mock
- 脱敏摘要
- 测试专用 `ScriptedHumanGateway`
- 当前 SQLite / 本地 artifacts / `InMemoryBus` 不替换

## 已知限制

1. 真实模型输出不稳定。
2. 核心文档本次未 pass。
3. 单次通过不代表质量合格。
4. 漏检默认不可判定。
5. 不默认进 CI。
6. `--auto-human` / `ScriptedHumanGateway` 仅测试用。

## 不能写成

- 真实 LLM 集成测试已完成
- 核心 pass 路径已验证
- 质量合格
- 真实闭环已默认进入 CI
- 生产监控已完成

## 继续禁止

- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、全并发安全或存储替换已完成

本项通过后是否进入下一项，需另行判定。
