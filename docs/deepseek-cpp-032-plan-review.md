# DeepSeek 对 C++ 收口计划的评审结论

对应分享：[DeepSeek 回复](https://chat.deepseek.com/share/mvby8c9ghutjhw53ia)  
对应提交材料：`docs/deepseek-cpp-032-reply.md`

日期：2026-12-24  
当前 HEAD：`49f9d7e`  
当前运行时基线 tag：`mvp-0.3.2-real-hardening`

## 总体判断

理解基本准确，计划方向正确，**可以开始 P0**。

需要调整 3 处门槛：

1. P0 执行顺序
2. push 前的安全清理
3. 纯文档提交后的 tag 策略

D0 范围同意，但应补隔离、权限、迁移和 CI 门槛。稳定性补样完成前，不进入阶段 D 实施。

## 逐条回答

### 1. 理解是否准确？C++ 是否按“有条件收口”记录？

准确。按“有条件收口 / 工程收口”记录，不写成稳定封版。

已列出的限制全部成立，并保留在 `docs/implementation-status.md` 中。

### 2. P0 是否先做：`49f9d7e` 真实回归、更新现状文档、push？

方向同意，但顺序建议调整为：

1. 先在 `49f9d7e` 上跑真实回归（核心或澄清任一条），确认与 `b9da4ef` 无运行时差异
2. 更新 `docs/implementation-status.md`
3. 提交文档（单独 commit，不改运行时）
4. push 前做安全清理
5. push
6. 视是否产生新 commit 决定 tag

push 前必须检查，这是原计划里缺的一项：

- `.gitignore` 是否排除 `.env`、`artifacts/`、`logs/`、`llm_traces/`
- 仓库中不能出现 API Key、`raw_output` 完整 trace、真实用户数据
- GitHub 仓库是公开还是私有，确认后再说
- 如果 `artifacts` 已进仓库，push 前清理或确认可公开
- 真实 LLM trace 含完整 `raw_output`，即使无 Key 也不建议进公开仓库

### 3. 未提交说明文档先提交，是否打 `mvp-0.3.3-real-hardening`？

不建议因为纯文档提交打 `real-hardening` 新 tag。

理由：

- `real-hardening` 应绑定运行时质量门禁；纯文档提交打同名系列 tag 会混淆“基线代码”和“文档快照”
- 之前规则是“若有修复，提交并打 `mvp-0.3.3-real-hardening`”，文档不是修复

建议：

| 情况 | 处理 |
|---|---|
| 只提交文档、不改运行时 | 单独 commit，不打 `real-hardening` tag；可打 `mvp-0.3.2-docs` 或不打 tag，记录 commit hash |
| 补样中发现运行时问题并修复 | 提交修复，打 `mvp-0.3.3-real-hardening` |
| 文档 + 运行时一起提交 | 打 `mvp-0.3.3-real-hardening`，并在文档中说明运行时差异 |

这样 `mvp-0.3.2-real-hardening` 继续作为运行时基线，文档 commit 不污染 tag 语义。

### 4. D0 设计文档是否按原范围写，稳定性补样完成前只讨论不实施？

同意，但 D0 范围建议补这些内容：

- 多 workflow 隔离的幂等键与存储设计：`message_id`、`correlation_id`、`workflow_id` 在并行下如何不冲突，SQLite / Redis 键怎么设计
- 回滚与权限的具体边界：谁能回滚、回滚到什么粒度、Agent 与人类的权限矩阵
- 数据迁移 / 兼容策略：从单进程本地文件迁到对象存储 / 消息总线时，旧工件和审计日志怎么处理
- 真实集成测试进 CI 的门槛：现在默认 skipped，D0 要说明是继续手动门禁还是设计受控 CI 任务

稳定性补样完成前只讨论、不实施，这个门槛保留。

## 修订后的执行顺序

```text
P0-1  在 49f9d7e 上跑一次真实回归（核心或澄清），记录结果
P0-2  更新 docs/implementation-status.md：
      - 真实证据绑定 mvp-0.3.1 / b9da4ef
      - mvp-0.3.2 / 49f9d7e 为补测与文档基线
      - C++ 为“有条件收口”
      - 列出已知限制
P0-3  提交文档（单独 commit，不改运行时）
P0-4  push 前安全检查：.gitignore、.env、artifacts、logs、llm_traces、API Key
P0-5  git push 到 origin
P0-6  tag 处理：纯文档提交不打 real-hardening 新 tag；可打 docs tag 或只记 commit hash

P1-1  稳定性补样：核心 2 次、澄清 2 次、宽负向 1 次
P1-2  记录每次最终状态、revision_attempt、首轮 fail 原因、是否误 pass/漏检/升级
P1-3  手动跑一次真实集成测试并记录结果，不默认进 CI
P1-4  输出 D0 设计文档（含补充的隔离/权限/迁移/CI 门槛）
P1-5  稳定性样本和 D0 评审通过前，不进入 D 实施

P2    若补样发现运行时修复，提交并打 mvp-0.3.3-real-hardening
```

## 一句话结论

计划可以开始，理解准确；P0 先跑 `49f9d7e` 真实回归，再提交文档、做 push 前安全清理、push；纯文档提交不要打 `real-hardening` 新 tag；D0 按原范围写并补隔离/权限/迁移/CI 门槛，稳定性补样完成前不进入 D 实施。
