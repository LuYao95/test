# 真实 LLM 核心 pass 路径稳定性补样与失败诊断

日期：2026-12-25  
范围：只对 `examples/sample_doc_pass.md` 做受控真实 LLM 补样与诊断。不改状态机、消息信封、Agent Schema、审查 prompt 或审查标准。

绑定提交：`ab75393a36efcb8c64da7e622dc027716990f308`  
开工基线：`mvp-0.3.13-real-llm-integration-close` / `ab75393`  
样本目录：本地 `logs/core_pass_stability/`，不入库。

## 样本结果

| 样本 | workflow_id | 开始时间 | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|---|---|
| 1 | `wf-core-pass-sample-1` | 2026-12-25T10:45:10Z | COMPLETED | partial | pass | approve | 1 |
| 2 | `wf-core-pass-sample-2` | 2026-12-25T10:45:40Z | COMPLETED | partial | pass | approve | 0 |
| 3 | `wf-core-pass-sample-3` | 2026-12-25T10:46:04Z | COMPLETED | partial | pass | approve | 0 |

3 次都到达 `COMPLETED`，最终审查都是 `pass`，人工都是 `approve`。  
这只能记为本次 3 个样本，不能写成稳定质量结论，也不能写成质量合格。

## 首轮 fail 原因

样本 1 首轮 fail，修订 1 次后 pass。首轮原因分类：

- `missing_case`：未覆盖解锁后首次失败从 1 开始计数
- `missing_case`：未覆盖登录前访问 `/home` 再登录进入 `/home`
- `case`：锁定用例步骤次数与预期矛盾
- `requirement`：上述验收点未覆盖

样本 2、3 首轮即 pass，没有首轮 fail 原因。

## 诊断

1. 上次真实集成中，核心文档最终 `verdict=fail → resolve`。本次 3 次补样都最终 pass，说明核心文档真实模式并非每次都 fail。
2. 样本 1 仍出现首轮 fail，说明首轮编写质量会波动。
3. 三次需求审查都是 `partial`，不是 `clear`。文档可继续编写，但仍有非阻塞问题。
4. 漏检没有独立金标准，三次都是 `determinable=false`、`value=null`。不能把“未发现漏检”写成质量合格。
5. 未观察到审查放过已记录的事实错误；但这不等于证明没有漏检。

## 是否接受为已知限制

接受以下已知限制，不改审查标准：

- 核心文档真实模式可以 pass，也可以首轮 fail 后修订再 pass
- 上次出现的最终 fail → resolve 仍是真实模型波动样本
- 3 次补样不能外推为长期稳定 pass
- 本项不是功能改造，也不改变审查标准

## 不能写成

- 核心 pass 路径已稳定验证
- 质量合格
- 真实 LLM 集成测试已完成
- 默认 CI 已覆盖真实闭环
