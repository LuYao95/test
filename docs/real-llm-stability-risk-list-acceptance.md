# 真实 LLM 多路径稳定性样本汇总与发布前风险清单：完成标准与回滚检查点

日期：2026-12-28  
范围：只读汇总现有真实 LLM 多路径补样结果，形成统一风险清单和发布前已知限制文档。  
限定：不改运行时、不改审查标准、不新增外部依赖；当前 SQLite/本地 artifacts/InMemoryBus 不替换；真实集成默认跳过，不默认进 CI。

不做：新增真实 LLM 补样；修改状态机、消息信封、Agent Schema、审查 prompt、审查标准；改写示例文档；Redis/S3；同一 `workflow_id` 内并行；删除 `main`；默认真实集成进 CI；生产监控；生产级权限平台；把汇总写成质量合格或稳定验证。

开工前基线：`mvp-0.3.19-clarification-loop-stability-close` / `f5c7a63`  
功能回滚点：`mvp-0.3.18-clarification-loop-stability` / `7fc3326`  
更早回滚点：`mvp-0.3.17-wide-doc-negative-sampling-close` / `cc80307` 不移动。  
不打新的 `real-hardening` tag。

评审结论口径：

> 真实 LLM 多路径稳定性样本汇总与发布前风险清单已在“只读汇总、不改运行时、不改审查标准、不新增外部依赖、当前 SQLite/本地 artifacts/InMemoryBus 不替换”的限定范围内进入评审；是否通过，需以验收对照和汇总文档为准。该结论不包含功能改造、默认 CI、质量合格结论、Redis/S3、同一 `workflow_id` 内并行或删除 `main`。本项通过不自动批准下一项开工。

## 完成标准

1. 只读汇总已收口的三条真实路径：核心 pass、宽文档负向、澄清闭环。
2. 每条路径写明样本绑定提交、样本结果、不能外推的结论。
3. 保留既有真实集成波动样本，不因后续补样删除。
4. 形成发布前风险清单：误 pass、漏检不可判定、模型波动、脚本化人类门禁、默认 CI 未覆盖真实闭环。
5. 形成已知限制文档，明确不能写成质量合格、稳定 pass、稳定 fail 或以后不会误 pass。
6. 不新增真实 LLM 调用，不改运行时代码。
7. 默认 `pytest` 仍为 `103 passed, 5 skipped` 不回归。
8. 汇总文档不含 API Key、`raw_output`、`llm_traces`。
9. 文档写明：本项只做只读汇总与风险登记，不是功能改造，不改变审查标准。

## 已知限制

1. 汇总只覆盖已记录样本，不能外推为长期稳定。
2. 漏检没有独立金标准。
3. `--auto-human` / `ScriptedHumanGateway` 仅用于测试。
4. 本地脱敏样本不入库，汇总以已提交诊断和评审结论为准。

## 回滚检查点

1. 本项失败时回退到 `mvp-0.3.19-clarification-loop-stability-close` / `f5c7a63`。
2. 功能回滚仍可退到 `mvp-0.3.18-clarification-loop-stability` / `7fc3326`。
3. 旧 tag 不移动。
4. 不 force push `main`，不删除 `main`。
5. `.env`、artifacts、logs、`raw_output`、`llm_traces`、脱敏样本不入库。
6. 失败时停止扩展 Redis/S3、同一 workflow 内并行、默认真集成进 CI。
