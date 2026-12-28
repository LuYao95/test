# 受控真实集成进 CI：摘要工件内容核验

日期：2026-12-28  
范围：核验一次手动运行上传的 `controlled-real-llm-summaries` 内容。只记录脱敏结果，不改运行时，不改审查标准，不执行生产发布。

记录绑定提交：`3f787478239866cabbd9cd69f30d61f5a366d46f`  
运行：`https://github.com/LuYao95/test/actions/runs/52279118142`  
run id：`52279118142`  
head_sha：`62e8323927054d44109f86fe8f65de35c4f940d0`  
artifact id：`18044430914`

## 工件核对

| 项 | 结果 |
|---|---|
| 工件名 | `controlled-real-llm-summaries` |
| zip 大小 | 1534 bytes |
| zip SHA256 | `c832022c84d50b76b9a7aff115d69eb64d84d959059b63ced07aaf1397170df6` |
| 与 GitHub digest 是否一致 | 一致 |
| 解压后文件数 | 3 |
| 是否仅 JSON 摘要 | 是 |

解压后文件：

| 文件 | 大小 | SHA256 |
|---|---|---|
| `wf-real-clarify-summary.json` | 607 | `b8cbc82bddebe5c369bd6c52652718ee951e55deb3ab5ea0b4bde0676660bc` |
| `wf-real-pass-summary.json` | 594 | `68c4b143d0b51f1c0f10c60babfc7f9b74bfee38f92c322985de4bd3f4102ace` |
| `wf-real-wide-summary.json` | 594 | `11b291ec006dc5b08c1440ae6d294944d4f68f1c937182bd33231c50ad1c95f8` |

未发现其他文件。zip 未入库。

## 脱敏检查

对 3 个 JSON 全文检索以下标记，均未出现：

- `raw_output`
- `llm_traces`
- `MAS_LLM_API_KEY`
- `api_key`
- `sk-`
- `Bearer`

摘要字段只包含：`workflow_id`、`state`、`verdict`、`human_decision`、`revision_attempt`、`req_review_status`、`false_pass`、`false_reject`、`missed_defect`。

## 本次样本结果

这些结果只记录本次运行，不能外推为长期稳定或质量合格。

| workflow_id | state | req_review_status | verdict | human_decision | revision_attempt |
|---|---|---|---|---|---|
| `wf-real-clarify` | COMPLETED | blocked | pass | approve | 2 |
| `wf-real-pass` | COMPLETED | partial | fail | resolve | 3 |
| `wf-real-wide` | COMPLETED | partial | fail | resolve | 3 |

补充口径：

- 澄清闭环本次先 `blocked`，最终 `pass` + `approve`
- 核心 pass 路径本次是 `fail → resolve`，不能写成稳定 pass
- 宽文档路径本次是 `fail → resolve`，不能写成稳定 fail
- 三次漏检都是 `determinable=false`、`value=null`

## 默认测试

本地默认 `pytest tests/ -v -rs`：

```text
109 passed, 5 skipped, 1 warning
```

5 个 skipped 仍是真实集成测试。默认未设置 `MAS_RUN_INTEGRATION=1`。

## 结论

本次摘要工件内容核验通过：文件列表仅为 3 个脱敏 JSON，未发现 API Key、`raw_output`、`llm_traces`。

该结论只关闭“摘要包未逐文件打开”这一限制。仍不能写成默认 CI 已覆盖真实闭环、真实 LLM 已稳定验证、质量合格或已经执行生产发布。

## 不能写成

- 默认 CI 已覆盖真实闭环
- 真实 LLM 已稳定验证
- 质量合格
- 风险已消除
- 已经执行生产发布
- 核心 pass 路径已稳定 pass
