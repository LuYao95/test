# 受控真实集成进 CI 正式评审结论

结论：受控真实集成进 CI 本项完全收口。限定范围内有条件通过评审。README 已补记，文档口径与当前运行时基线一致。已完成一次手动 `workflow_dispatch` 受控真实集成运行，结果成功。摘要工件内容核验已完成，“摘要包未逐文件打开”这一事实限制已关闭。正式结论与运行证据的口径补记已完成。

> 受控真实集成进 CI，本项完全收口：在“仅手动或定时触发、不默认每次 PR、只跑三条路径、失败只告警、密钥不入库、默认 pytest 仍跳过真实集成、不改状态机/Schema/审查标准”的限定范围内有条件通过评审。该结论不包含质量合格结论、生产发布执行、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。已完成一次手动触发，结果成功；该结果仅证明本次受控手动运行通过，不代表默认 CI 已覆盖真实闭环，也不代表真实 LLM 已稳定验证或质量合格。关闭的只是“摘要包未逐文件打开”这一事实限制，不是质量结论。

条件：

1. 验收标准先提交：`858704c`
2. 实现后提交：`4929e59`
3. 结论首次落库前 `HEAD` / `origin/master` 均为 `4929e59`，写沟通稿前工作区干净；沟通稿按约定不入库
4. `aefa1a8..858704c` 仅新增验收标准，运行时未变
5. 默认测试：`109 passed, 5 skipped, 1 warning`，即原有 `103` 加 6 个新增契约测试
6. 结论首次落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.32-controlled-real-llm-ci`，指向 `a576127`，旧 tag 不移动
7. 开工前基线 tag `mvp-0.3.31-implementation-order-production-release-authorization-close` / `aefa1a8` 是上一项收口基线，不是本项结论 tag
8. 发布候选基线仍为 `mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
9. README 基线补记：`e673c04`，docs-only，运行时未变；README 已写当前阶段基线 `mvp-0.3.32-controlled-real-llm-ci` / `a576127`
10. 结论首次落库时曾写“README 基线记录滞后”，该表述只记录补记前历史状态；README 补记后已改为“README 已补记，文档与基线一致”
11. 结论首次落库时曾写“未在 GitHub 实际运行”，该表述只记录补证据前历史状态
12. 已完成一次手动 `workflow_dispatch`：run `#1` / `52279118142`，head_sha `62e8323`，结果 Success，真实集成测试 `4 passed in 209.06s`
13. 运行证据提交：`668d7f6`，docs-only，运行时未变
14. `1e5bee4` 仍为一次性历史沟通稿存档例外；此后沟通稿不再入库
15. 摘要工件内容核验提交：`b96c57a`，docs-only，运行时未变
16. DeepSeek 判定事实核验已完成、该限制可关闭；补记前正式结论仍保留旧限制表述，`57adbe5` 补记引用 `b96c57a` 和核验结论
17. 关闭的只是“摘要包未逐文件打开”这一事实限制，不是质量结论
18. 正式结论与运行证据口径补记：`57adbe5`，docs-only，已 push，运行时未变
19. DeepSeek 判定正式结论口径已同步，该事实限制可写成已关闭、文档与基线一致
20. 阶段基线 tag 仍为 `mvp-0.3.32-controlled-real-llm-ci` / `a576127`；`57adbe5` 为 docs-only 领先；旧 tag 未移动；未打新 `real-hardening` tag

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/controlled-real-llm-ci-acceptance.md`，提交 `858704c`
- 实现提交：`4929e59`
- 默认测试：`109 passed, 5 skipped, 1 warning`
- 回滚点：`mvp-0.3.31-implementation-order-production-release-authorization-close` / `aefa1a8`
- 功能回滚点：`mvp-0.3.30-implementation-order-production-release-authorization` / `e292938`
- 授权记录中的历史实施回滚点：`mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`，不单独作为本项回滚点
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 阶段基线 tag：`mvp-0.3.32-controlled-real-llm-ci` / `a576127`
- README 补记提交：`e673c04`，docs-only，运行时未变
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 本项未改状态机、消息信封、Agent Schema、审查 prompt、审查标准
- 本项未实施 Redis/S3、同一 `workflow_id` 内并行、删除 `main`、生产级权限平台或生产监控平台
- 本项未执行生产发布
- 运行证据：`docs/controlled-real-llm-ci-run-evidence.md`，提交 `668d7f6`
- 摘要工件内容核验：`docs/controlled-real-llm-ci-artifact-verification.md`，提交 `b96c57a`
- 正式结论与运行证据口径补记：`57adbe5`，docs-only，运行时未变
- 本次运行：`https://github.com/LuYao95/test/actions/runs/52279118142`

## 实现口径

本次实现完成：

- workflow 配置：`.github/workflows/controlled-real-llm-integration.yml`
- 说明文档：`docs/controlled-real-llm-ci.md`
- 契约测试：`tests/test_controlled_real_llm_ci.py`，共 6 个
- 真实集成测试在设置 `MAS_CI_SUMMARY_DIR` 时额外写出脱敏摘要

实现范围：

- 触发仅 `workflow_dispatch` 和 schedule `0 18 * * *`
- 不含 `pull_request`、`push`、`pull_request_target`
- `permissions: contents: read`
- `continue-on-error: true`，失败只告警，不阻塞合并
- 只跑 `tests/test_real_llm_integration.py`
- 密钥来自 GitHub Secrets
- `MAS_LLM_TRACE_RAW_OUTPUT=false`
- 只上传 `logs/controlled_ci/*.json`
- 默认 `pytest` 仍跳过真实集成

手动运行证据：

- 已完成一次手动 `workflow_dispatch` 受控真实集成运行，结果成功
- run：`#1` / `52279118142`
- head_sha：`62e8323927054d44109f86fe8f65de35c4f940d0`
- 真实集成测试：`4 passed in 209.06s`
- 工件：`controlled-real-llm-summaries`，artifact id `18044430914`
- 摘要包已逐文件核验：zip SHA256 与 GitHub digest 一致，解压仅 3 个脱敏 JSON，未出现 `raw_output`、`llm_traces`、`MAS_LLM_API_KEY`、`api_key`、`sk-`、`Bearer`
- 核验文档：`docs/controlled-real-llm-ci-artifact-verification.md`，提交 `b96c57a`
- 本次样本只记录本次运行：澄清闭环 `pass` + `approve`，`revision_attempt=2`；核心 pass 路径 `fail → resolve`，`revision_attempt=3`；宽文档路径 `fail → resolve`，`revision_attempt=3`；漏检 `determinable=false`、`value=null`
- 该结果仅证明本次受控手动运行通过
- 不得写“默认 CI 已覆盖真实闭环”或“真实 LLM 已稳定验证”
- 不得写“核心 pass 路径已稳定 pass”

当前实际状态：

- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`，或受控 workflow 显式触发
- 默认本地 `pytest` 仍不跑真实集成
- 受控 workflow 已完成一次手动运行，结果成功
- `main`：仍保留，未删除
- 存储：仍为 SQLite / 本地 artifacts / `InMemoryBus`
- 生产发布：批准保留，但暂不执行

## 通过范围只覆盖

- 受控真实集成 CI 配置、文档和契约测试
- 仅手动或定时触发
- 不默认每次 PR
- 失败只告警
- 密钥不入库
- 默认 `pytest` 仍跳过真实集成
- 不改状态机、Schema、审查标准

## 已知限制

1. 真实模型输出不稳定，单次结果不能外推为长期稳定。
2. 核心 pass 路径不强制 `verdict=pass`。
3. 宽文档路径允许 fail 后修订或升级。
4. 漏检默认不可判定。
5. `--auto-human` / `ScriptedHumanGateway` 仅测试用。
6. 失败只告警，不代表合并门禁已覆盖真实闭环。
7. 本次只完成一次手动运行成功，不能外推为长期稳定。
8. 摘要工件内容核验已完成；关闭的只是“摘要包未逐文件打开”这一事实限制，不是质量结论。
9. 核心 pass 路径本次是 `fail → resolve`，不能写成稳定 pass。
10. 生产发布批准保留，但暂不执行。

## 不能写成

- 默认 CI 已覆盖真实闭环
- 真实集成已进入每次 PR 的 CI
- 真实 LLM 已稳定验证
- 质量合格
- 风险已消除
- 已经执行生产发布
- 核心 pass 路径已稳定 pass
- 已经实施 Redis/S3、同一 workflow 内并行、删除 main、生产级权限平台或生产监控平台

## 后续边界

本项通过后是否进入下一项，需另行判定。当前授权只覆盖受控真实集成进 CI；其他已解除项暂不实施。若按此前建议，下一项只能先做只读的“删除 `main` 实施授权记录”，不能直接删除 `main`。生产发布仍暂不执行。

本项完全收口后，仍不得把一次手动运行成功写成默认 CI 已覆盖真实闭环或真实 LLM 已稳定验证，也不得把核心 pass 路径本次 `fail → resolve` 写成稳定 pass。未另开下一项授权前，不得删除 `main`，不得执行生产发布。若申请下一项，只能先做只读的下一项授权记录；记录收口后才能另开实施项。
