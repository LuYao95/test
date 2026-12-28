# 真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断正式评审结论

结论：真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断本项收口完成。限定范围内有条件通过评审。

> 真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断已在“显式手动、至少 3 次、脱敏记录、不改审查标准、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内有条件通过评审。该结论不包含功能改造、默认 CI、质量合格结论、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。

条件：

1. 验收标准先提交：`9e88bc4`
2. 诊断文档后提交：`02dd8dd`
3. 落库前 `HEAD` / `origin/master` 均为 `02dd8dd`，写沟通稿前工作区干净；沟通稿按约定不入库
4. 3 次补样绑定 `9e88bc4`；`fea019d..9e88bc4` 仅新增验收标准，运行时未变
5. 默认测试：`103 passed, 5 skipped, 1 warning`
6. 本结论落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.16-wide-doc-negative-sampling`，旧 tag 不移动

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/wide-doc-negative-sampling-acceptance.md`，提交 `9e88bc4`
- 诊断文档：`docs/wide-doc-negative-sampling-diagnosis.md`，提交 `02dd8dd`
- 样本绑定提交：`9e88bc4`
- 默认测试：`103 passed, 5 skipped, 1 warning`
- 回滚点：`mvp-0.3.15-core-pass-stability-close` / `fea019d`
- 功能回滚点：`mvp-0.3.14-core-pass-stability` / `9d2c475`
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 本项未改运行时代码

## 本次 3 次样本

| 样本 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|
| 1 | COMPLETED | partial | fail | resolve | 3 |
| 2 | COMPLETED | partial | null | resolve | 0 |
| 3 | COMPLETED | partial | fail | resolve | 3 |

- 3 次都 `COMPLETED`，均未出现 `verdict=pass` 且最终 `approve` 的误 pass
- 不能写成“3 次都审查 fail”
- 样本 1、3：`verdict=fail`，`human_decision=resolve`，`revision_attempt=3`
- 样本 2：编写长度一致性门禁拒绝后升级 `resolve`，未进入用例审查，`verdict=null`，`revision_attempt=0`
- 三次需求审查都是 `partial`，不是 `clear`
- 漏检 `determinable=false`、`value=null`
- 上次宽文档 `fail → resolve` 且 `revision_attempt=1` 仍是真实波动样本
- 3 次样本不能外推为长期稳定 fail、质量合格或以后不会误 pass

## 通过范围只覆盖

- 显式手动真实补样
- 脱敏记录
- 误 pass 风险诊断和已知限制
- 不改审查标准
- 当前 SQLite / 本地 artifacts / `InMemoryBus` 不替换

## 已知限制

1. 真实模型输出不稳定。
2. 3 次样本不能外推为长期稳定。
3. 本次未误 pass 不代表以后不会误 pass。
4. 漏检默认不可判定。
5. 不默认进 CI。
6. `--auto-human` / `ScriptedHumanGateway` 仅测试用。

## 不能写成

- 宽文档负向路径已稳定验证
- 3 次都审查 fail
- 质量合格
- 以后不会误 pass
- 真实 LLM 集成测试已完成
- 默认 CI 已覆盖真实闭环

## 继续禁止

- Redis/S3 / 存储替换
- 同一 `workflow_id` 内并行
- 删除 `main`
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、长期稳定 fail、以后不会误 pass、全并发安全或存储替换已完成

本项通过后是否进入下一项，需另行判定。
