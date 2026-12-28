# 第二次禁止项解除或生产发布人工决策记录正式评审结论

结论：第二次禁止项解除或生产发布人工决策记录本项完全收口。限定范围内有条件通过评审。README 已补记，文档与基线一致。

> 第二次禁止项解除或生产发布人工决策记录，本项完全收口：在“只读记录、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内有条件通过评审。该结论不包含功能改造、默认 CI 改造、质量合格结论、生产发布执行、Redis/S3 实施、同一 `workflow_id` 内并行实施或删除 `main`。本项通过不自动批准下一项开工。记录解除或批准生产发布不等于已经实施或已经执行生产发布。

条件：

1. 验收标准先提交：`d6e8a00`
2. 人工决策记录后提交：`7ec2b92`
3. 结论首次落库前 `HEAD` / `origin/master` 均为 `7ec2b92`，写沟通稿前工作区干净；沟通稿按约定不入库
4. 记录绑定 `d6e8a00`；`7859580..d6e8a00` 仅新增验收标准，运行时未变
5. 默认测试：`103 passed, 5 skipped, 1 warning`
6. 结论首次落库后打非 `real-hardening` 阶段基线 tag `mvp-0.3.28-second-prohibition-lift-production-release-decision`，指向 `98c17f8`，旧 tag 不移动
7. 开工前基线 tag `mvp-0.3.27-prohibition-lift-production-release-decision-close` / `7859580` 是上一项收口基线，不是本项结论 tag
8. 发布候选基线仍为 `mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
9. README 基线补记：`c8fd3d2`，docs-only，运行时未变；README 已写当前阶段基线 `mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`
10. 结论首次落库时曾写“README 基线记录滞后”，该表述只记录补记前历史状态；README 补记后已改为“README 已补记，文档与基线一致”
11. `1e5bee4` 仍为一次性历史沟通稿存档例外；此后沟通稿不再入库

本结论依据 DeepSeek 对正式评审材料的判定落库。实现侧不能直接与 DeepSeek 对话。沟通稿不入库。

## 评审依据

- 完成标准与对照：`docs/second-prohibition-lift-or-production-release-decision-acceptance.md`，提交 `d6e8a00`
- 人工决策记录：`docs/second-prohibition-lift-or-production-release-decision.md`，提交 `7ec2b92`
- 记录绑定提交：`d6e8a00`
- 默认测试：`103 passed, 5 skipped, 1 warning`
- 回滚点：`mvp-0.3.27-prohibition-lift-production-release-decision-close` / `7859580`
- 功能回滚点：`mvp-0.3.26-prohibition-lift-production-release-decision` / `7b6bc3d`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 阶段基线 tag：`mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`
- README 补记提交：`c8fd3d2`，docs-only，运行时未变
- 旧 tag 不移动；不打新的 `real-hardening` tag
- 本项未改运行时代码，未新增真实 LLM 调用
- 本项未改 CI，未删除 `main`，未替换存储，未执行生产发布

## 人工决定口径

- 决定人：当前用户
- 决定时间：2026-12-28
- 决定方式：逐项明确选择
- 非 `--auto-human` / `ScriptedHumanGateway` 代填
- 人工决定：批准生产发布；解除全部禁止项；本项只记录决定，不实施任何被解除项，也不执行生产发布

逐项决定：

| 事项 | 决定 |
|---|---|
| 生产发布 | 批准生产发布 |
| Redis/S3 / 存储替换 | 解除禁止，但本项不实施 |
| 同一 `workflow_id` 内并行 | 解除禁止，但本项不实施 |
| 删除 `main` | 解除禁止，但本项不实施 |
| 默认真实集成进 CI | 解除禁止，但仅允许受控 CI：手动或定时触发，不默认每次 PR 跑；只跑三条路径；失败只告警不阻塞合并。本项不实施 |
| 生产级多租户权限平台 | 解除禁止，但本项不实施 |
| 生产监控平台 | 解除禁止，但本项不实施 |

此前“继续不批准生产发布、全部禁止项继续禁止”的旧决定由本次新决定覆盖。覆盖仅发生在决策记录层，历史记录保留。

当前实际状态未变：

- 默认运行：Mock
- 真实 LLM：仅显式 `--real-llm` 或 `MAS_RUN_INTEGRATION=1`
- 默认 CI：仍不跑真实集成
- `main`：仍保留，未删除
- 存储：仍为 SQLite / 本地 artifacts / `InMemoryBus`

范围与基线：

- 仓库：`https://github.com/LuYao95/test`
- 分支：`master`
- 当前阶段基线：`mvp-0.3.28-second-prohibition-lift-production-release-decision` / `98c17f8`
- 发布候选基线：`mvp-0.3.22-pre-release-human-risk-acceptance` / `6c6a523`
- 本项回滚点：`mvp-0.3.27-prohibition-lift-production-release-decision-close` / `7859580`
- 功能回滚点：`mvp-0.3.26-prohibition-lift-production-release-decision` / `7b6bc3d`

已知限制保留：

- R1–R9 仍作为已知限制
- 记录“批准生产发布”不等于已经执行生产发布
- 记录“解除禁止”不等于禁止项已实施
- 风险接受不等于风险消失
- 漏检不可判定
- `ScriptedHumanGateway` 仅测试用，且未用于本次人工决定

## 通过范围只覆盖

- 只读记录人工是否解除禁止、是否批准生产发布
- 决定范围、回滚点和仍禁止或已解除事项
- 不改运行时
- 不改审查标准
- 不改 CI
- 不删除 `main`
- 不替换存储
- 不执行生产发布
- 当前 SQLite / 本地 artifacts / `InMemoryBus` 不替换

## 已知限制

1. 记录“批准生产发布”不等于已经执行生产发布，也不等于质量合格。
2. 记录“解除禁止”不等于禁止项已实施。
3. 风险接受不等于风险消失。
4. 真实模型输出不稳定。
5. 漏检默认不可判定。
6. 默认 CI 仍不跑真实集成。
7. `--auto-human` / `ScriptedHumanGateway` 仅测试用，且未用于本次人工决定。

## 不能写成

- 已经执行生产发布
- 已经实施 Redis/S3、同一 workflow 内并行、删除 main、受控真实集成进 CI、生产级权限平台或生产监控平台
- 质量合格
- 风险已消除
- 真实 LLM 多路径已稳定验证
- 以后不会误 pass
- 可以发布为生产质量结论
- 默认 CI 已覆盖真实闭环

## 后续边界

本项通过后是否进入下一项，需另行判定。下一项只能是只读的“实施顺序与生产发布执行授权记录”。该记录项本身不得实施任何被解除项，也不得执行生产发布。记录收口后，才能另开单个实施项；每个实施项单独验收标准、回滚点和评审结论。生产发布执行也单独开项。

本项完全收口后，仍不得把批准生产发布或解除禁止写成已经实施或已经执行生产发布。未另开实施项或生产发布执行项前，不得开工实施，也不得执行生产发布。
