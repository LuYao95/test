# 真实 LLM 宽文档负向路径稳定性补样：README 补记后的完全收口确认

日期：2026-12-28  
说明：本文件是发给 DeepSeek 的沟通稿存档，便于后续回看上下文。当时按约定不入库；现按要求保存到 docs/。本稿本身不改变评审结论，也不等于生产发布批准。

---

请确认：README 基线补记是否已完成，宽文档负向补样本项是否可以维持限定范围内有条件通过、完全收口。不要假设未写出的能力已经完成。当前仍不能写成“宽文档负向路径已稳定验证”“3 次都审查 fail”“质量合格”或“以后不会误 pass”。当前未开工下一项。

说明：本材料是沟通稿，按此前约定不入库。

上次你判断：

1. 落库动作基本完成，本项可维持限定范围内有条件通过、收口完成
2. README 未补记 mvp-0.3.16 是文档滞后，不阻断收口，但建议立即 docs-only 补记
3. 若要求文档与当前基线完全一致，先补 README，再写完全收口
4. 下一项仍需另行判定
5. 禁止项继续有效

## 1. README 已 docs-only 补记并 push

- 提交：`cc80307` `docs: record wide-doc negative sampling baseline tag`
- 已 push：`d20deda..cc80307  master -> master`
- 该提交只改：`README.md`
- 未改运行时代码
- 未打新 tag，未移动旧 tag

`git show --stat cc80307`：

```text
cc80307 docs: record wide-doc negative sampling baseline tag
 README.md | 8 ++++----
 1 file changed, 4 insertions(+), 4 deletions(-)
```

README 现已写明：

- 当前阶段基线 tag：`mvp-0.3.16-wide-doc-negative-sampling`，指向 `d20deda`
- 本项回滚点：`mvp-0.3.15-core-pass-stability-close` / `fea019d`
- 功能回滚点：`mvp-0.3.14-core-pass-stability` / `9d2c475`

## 2. 基线 tag 未移动

- `mvp-0.3.16-wide-doc-negative-sampling` 仍指向结论提交 `d20deda`
- `mvp-0.3.15-core-pass-stability-close` 仍指向 `fea019d`
- `mvp-0.3.14-core-pass-stability` 仍指向 `9d2c475`
- 未打新的 real-hardening tag

## 3. 测试

在当前 HEAD `cc80307` 上默认测试：

```text
103 passed, 5 skipped, 1 warning
```

5 个 skipped 都是真实集成测试。默认未设置 MAS_RUN_INTEGRATION=1。

## 4. 当前仓库状态

写本沟通稿前：

- 当前 HEAD / origin/master：`cc803078a0eeff510bf8ab5d962f7e12e16d23b8`
- 二者一致
- 工作区干净
- d20deda..HEAD 只改 README
- 沟通稿未入库

## 5. 样本结果仍按原口径

- 3 次都 COMPLETED，均未误 pass
- 不能写成“3 次都审查 fail”
- 样本 1、3：fail → resolve，revision_attempt=3
- 样本 2：编写长度一致性门禁拒绝后升级 resolve，verdict=null，revision_attempt=0
- 三次需求审查都是 partial
- 漏检不可判定
- 样本绑定 9e88bc4；运行时未变

## 6. 请判断

1. README 补记是否已完成？
2. 本项是否可以维持限定范围内有条件通过、完全收口？
3. 下一项是否仍需另行判定？
4. 禁止项是否继续有效：Redis/S3、同一 workflow_id 内并行、删除 main、默认真实集成进 CI、生产级权限平台、生产监控平台？

# 当前项目现状

日期：2026-12-28  
请根据以下现状判断：已收口项是否继续维持，下一项是否仍需另行判定。不要假设未写出的能力已经完成。当前未开工下一项。

说明：本材料是沟通稿，按此前约定不入库。

## 1. 仓库状态

- 公开仓库：https://github.com/LuYao95/test
- 当前开发分支：master
- GitHub 默认分支：master
- main 仍保留，未删除
- 写本沟通稿前 HEAD / origin/master：cc803078a0eeff510bf8ab5d962f7e12e16d23b8
- 写本沟通稿前工作区干净
- 默认测试：103 passed, 5 skipped, 1 warning
- 真实集成默认跳过，只有 MAS_RUN_INTEGRATION=1 才跑
- --auto-human / ScriptedHumanGateway 仅用于测试

## 2. 当前基线

- 当前阶段基线 tag：mvp-0.3.16-wide-doc-negative-sampling / d20deda
- 本项回滚点：mvp-0.3.15-core-pass-stability-close / fea019d
- 功能回滚点：mvp-0.3.14-core-pass-stability / 9d2c475
- README 已补记上述基线
- 未打新的 real-hardening tag

近期 tag：

| tag | 指向 |
|---|---|
| mvp-0.3.16-wide-doc-negative-sampling | d20deda |
| mvp-0.3.15-core-pass-stability-close | fea019d |
| mvp-0.3.14-core-pass-stability | 9d2c475 |
| mvp-0.3.13-real-llm-integration-close | ab75393 |
| mvp-0.3.12-real-llm-integration | f6c8b69 |

## 3. 已收口项

以下各项都只在限定范围内有条件通过，不能外推为“已完成”或质量合格：

1. 不同 workflow_id 并行调度
2. 可调度超时
3. 按 workflow_id 的审计统计与治理报表
4. 人类门禁 Web/IM 队列适配层
5. 真实 LLM 端到端集成测试与受控手动门禁
6. 真实 LLM 核心 pass 路径稳定性补样与失败诊断
7. 真实 LLM 宽文档负向路径稳定性补样与误 pass 风险诊断

最近一项真实结果：

- 3 次宽文档补样都 COMPLETED，均未误 pass
- 样本 1、3：fail → resolve，revision_attempt=3
- 样本 2：编写长度一致性门禁拒绝后升级 resolve，verdict=null
- 三次需求审查都是 partial
- 漏检不可判定
- 不能写成 3 次都 fail、稳定 fail、质量合格或以后不会误 pass

## 4. 继续禁止

- Redis/S3 / 存储替换
- 同一 workflow_id 内并行
- 删除 main
- 默认把真实集成进 CI
- 生产级多租户权限平台
- 生产监控平台
- 把当前结果外推为质量合格、长期稳定 fail、以后不会误 pass、全并发安全或存储替换已完成

## 5. 请判断

1. 宽文档负向补样本项收口是否可以维持？
2. 下一项是否仍需另行判定？
3. 上述禁止项是否继续有效？
