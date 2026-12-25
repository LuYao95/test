# 人类门禁 Web/IM 队列适配层

本项只把现有人类门禁接到待办查询和决策提交，不改状态机、消息信封或 Agent Schema。继续使用本地 SQLite、本地 artifacts 和 `InMemoryBus`。

## 运行

先启动等待中的工作流：

```bash
python -m orchestrator.run --doc examples/sample_doc.md --mock --human-queue
```

另开终端查看待办或提交决策。接口需要环境变量 `MAS_HUMAN_TOKEN`，密钥不入库、不进日志、不进响应。

```bash
set MAS_HUMAN_TOKEN=replace-me
python -m orchestrator.human_api list
python -m orchestrator.human_api decide --decision-id hd-xxxx --decision approve --notes ok
python -m orchestrator.human_api serve --host 127.0.0.1 --port 8765
```

HTTP：

- `GET /human/tasks?status=pending`
- `GET /human/tasks/{decision_id}`
- `POST /human/tasks/{decision_id}/decision`

`GET` 和 `POST` 都需要 `Authorization: Bearer <token>`。正文仍使用现有 HumanDecision 字段；澄清任务可额外带 `answers`。

查询响应只返回待办摘要和作答所需字段，不返回 token、`llm_traces` 或 `raw_output`。

可选 `MAS_HUMAN_WEBHOOK`：只推送 `workflow_id`、`decision_id`、`kind`、`state` 和回写路径，失败不阻断编排。

HTTP 默认绑定 `127.0.0.1`，只用于本地或受信网络。不要直接暴露公网；若必须外网访问，需反向代理、TLS 和限流。

## 限制

1. 编排器恢复依赖仍在等待的 runner 进程，不是分布式人类队列。
2. IM/Webhook 只提醒，不在聊天里直接改工件。
3. CLI 与 `--auto-human` 仍保留；`--auto-human` 仅用于测试。
4. 本项不是生产级多租户权限平台，也不包含 Redis/S3 存储替换。
5. 幂等依赖本地 `logs/human_queue/submitted/` 文件，不是跨存储后端的分布式幂等。
6. 当前实际形态是本地 HTTP + CLI + 可选 Webhook 提醒，不是完整 IM 机器人。
