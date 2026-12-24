# 阶段 C 疑问答复

对应 DeepSeek 分享：[阶段 C 判定回复](https://chat.deepseek.com/share/f1t7rkghwb5lanx7xh)

下面按本地产物和代码核对后，回答 DeepSeek 提出的疑问。

## 1. 阶段 C 该怎么判定？

同意 DeepSeek 的判断：**有条件通过，不是完全通过。**

已完成：
- 三轮 fail 诊断
- 推理层加固
- 超时审计
- `26 passed, 1 skipped`

未完成：
- 真实 `pass` 路径没有走通
- 阶段 C 改动尚未再次提交，也未打 tag

## 2. `sample_doc_pass.md` 上需求审查为什么仍是 `blocked`？

`wf-real-pass-path` 的需求审查结果在 `artifacts/wf-real-pass-path/req_review/rr-001.json`：

- `overall_status=blocked`
- `blocking_count=2`
- `major_count=5`
- `minor_count=3`
- 共 10 个 issues

两个 blocker 是：

1. 失败计数口径未定义：是否按规范化邮箱聚合、是否跨会话/IP/设备、是否有时间窗口
2. 锁定期间与解锁后的边界不清：锁定期间再失败是否延长锁定、解锁是惰性还是定时、解锁后计数从几开始

其余 major/minor 包括邮箱字符集、密码长度计数单位、禁用/未激活是否计入失败、会话载体与过期行为、登录回跳、提示展示形式等。

判断：

- 这不是完全误判。示例文档虽然比原稿完整，但仍留下可继续追问的边界。
- 需求审查 Agent 偏细，会把实现级细节也当成阻塞项。
- 所以 `blocked` 同时包含“文档仍可再写清”和“审查追问过深”两部分。

## 3. 审查 Agent 看不到澄清结论，这个判断对吗？

对。这是当前实现的事实。

`agents/test_case_reviewer/client.py` 传给审查 Agent 的输入只有：

- `doc_ref`
- `document`
- `case_set_ref`
- `case_set`

没有：

- `clarification_record`
- `clarification_notes`
- `assumptions_ref`

`case_review.requested` 的 payload 也只有 `review_id`、`doc_ref`、`case_set_ref`。

编写 Agent 能看到澄清结论，审查 Agent 看不到。因此审查只能按原始文档核验用例预期。

## 4. 真实 pass 走不通，是不是只因为审查看不到澄清？

不是唯一原因，但是主因之一。这次还有另外两个问题。

### 4.1 自动澄清答非所问

`--auto-human` 的关键词匹配在这次新问题上失效了。例如：

- 问题“失败计数是否跨会话共享？”因为含有“会话”，被回答成“登录成功后进入 /home，并建立有效期 2 小时的会话。”
- 多个锁定、邮箱、密码问题被回答成“连续失败 5 次后锁定 15 分钟”。

所以这次真实 pass 路径验证，澄清输入本身就不合格。

### 4.2 编写 Agent 仍把未确认假设写进用例

`cs-001-v1.json` 的 `assumptions_used` 直接沿用了需求审查里的未验证假设，例如：

- 失败计数按规范化邮箱聚合
- 锁定到期采用惰性判定
- 会话过期后重定向到登录页
- 允许多端同时登录

审查 Agent 随后判定这些预期缺少需求依据，给出 `fail`。

### 4.3 审查本身也有依据

第一轮审查指出：

- 锁定期间正确密码场景覆盖不足
- 解锁后失败计数是否从 0 开始未覆盖
- `permission` 覆盖为 `missing`

这些不是单纯因为“看不到澄清”才 fail。

## 5. 真实 pass 路径未走通，是否阻断下一阶段？

同意 DeepSeek：

- **阻断规模化阶段**：单文档真实 pass 都没走通，不适合做多文档并行、Web 队列、Redis/S3
- **不阻断修复阶段**：下一步应做 C+，先补输入契约和文档，再重跑真实 pass

## 6. 下一步该先做什么？

建议顺序：

1. 先提交当前阶段 C 改动。是否打 tag 由负责人决定。
2. 修复 `--auto-human` 的错误匹配，避免再出现答非所问。
3. 把澄清结论传给审查 Agent，不改 Schema 字段语义。
4. 收紧 `sample_doc_pass.md`，补上失败计数口径和锁定边界。
5. 真实模式重跑 pass 路径。
6. 走通后再打 `mvp-0.3-real-hardening`。

不建议现在做：
- 放宽 Schema
- 为了 pass 降低审查标准
- 直接进入多文档并行或 Web 队列

## 7. 可直接回贴给 DeepSeek 的文本

```text
你提出的疑问已按本地产物和代码核对，答复如下。

1. 阶段 C 判定
同意“有条件通过，不是完全通过”。
诊断、推理层加固、超时审计、26 个回归测试已完成。
真实 pass 路径未走通；阶段 C 改动尚未再次提交，也未打 tag。

2. sample_doc_pass.md 为什么仍被判定 blocked
wf-real-pass-path 的需求审查结果：
overall_status=blocked
blocking_count=2
major_count=5
minor_count=3
共 10 个 issues。

两个 blocker：
- 失败计数口径未定义：是否按规范化邮箱聚合、是否跨会话/IP/设备、是否有时间窗口
- 锁定期间与解锁后的边界不清：锁定期间再失败是否延长锁定、解锁是惰性还是定时、解锁后计数从几开始

这不是完全误判。文档比原稿完整，但仍有可追问边界；同时需求审查 Agent 偏细，会把实现级细节也当成阻塞项。

3. 审查 Agent 是否看不到澄清结论
是。当前审查 Agent 输入只有 doc_ref、document、case_set_ref、case_set。
没有 clarification_record / clarification_notes。
case_review.requested payload 也只有 review_id、doc_ref、case_set_ref。
编写 Agent 能看到澄清结论，审查 Agent 看不到。

4. 真实 pass 走不通是不是只因为审查看不到澄清
不是唯一原因，但是主因之一。这次还有：
- --auto-human 关键词匹配失效，出现答非所问。例如“失败计数是否跨会话共享”被回答成“登录成功后进入 /home，并建立 2 小时会话”。
- 编写 Agent 把需求审查中的未验证假设写进 assumptions_used 和用例预期。
- 审查本身也有依据，例如锁定期间正确密码场景覆盖不足、permission 覆盖 missing。

5. 真实 pass 未走通是否阻断下一阶段
阻断规模化阶段。
不阻断修复阶段。下一步应做 C+：补审查输入、修正自动澄清、收紧文档、重跑真实 pass。

6. 下一步建议顺序
1) 提交当前阶段 C 改动
2) 修复 --auto-human 错误匹配
3) 把澄清结论传给审查 Agent，不改 Schema 字段语义
4) 收紧 sample_doc_pass.md
5) 真实模式重跑 pass 路径
6) 走通后再打 mvp-0.3-real-hardening

不建议现在放宽 Schema、降低审查标准，或直接进入多文档并行 / Web 队列。
```
