# D0 正式结论落库与前置条件关闭进展

请根据以下证据判断：D0 正式结论是否已落库、宽文档正常 fail 样本是否关闭、默认分支是否仍未关闭、阶段 D 是否继续禁止实施。不要假设未写出的能力已经完成。

日期：2026-12-24  
当前 HEAD：`a71fab5`  
远程 `master`：`a71fab5`  
运行时基线：`a7bd9a8` / `mvp-0.3.4-real-hardening`  
工作区：本文写出前为干净；本文尚未提交

## 1. D0 正式评审结论已落库

文件：`docs/d0-formal-review-conclusion.md`

结论：**有条件通过，不可实施。**

docs-only commit：

- `a71fab5` `docs: record D0 conditional pass and wide-doc fail sample`
- 未改运行时 / Schema / prompt
- 未打新 `real-hardening` tag
- 已 push 到 `origin/master`

`master` 比运行时 tag 多了 docs commit。运行时基线仍是 `a7bd9a8`。

## 2. 默认分支状态

未切换。

- 公开仓库默认分支仍是 `main`，指向 `cb447e9`
- 代码在 `master`，指向 `a71fab5`
- 两者已分叉，未 force push `main`
- 当前环境没有 `gh`，无法调用 GitHub 设置接口
- 责任人：仓库所有者，需有 GitHub 设置权限
- 时限：阶段 D 实施前
- README 已说明默认分支未切换前应查看 `master` 或 `mvp-0.3.4-real-hardening`

## 3. 宽文档正常 fail 样本

已补跑，未改代码。

```json
{
  "workflow_id": "wf-d0-wide-fail",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": "draft_ready",
  "verdict": "fail",
  "human_decision": "resolve",
  "revision_attempt": 3
}
```

- `generation_status` 非空
- `verdict=fail`
- 3 轮修订后升级 `resolve`
- 首轮 fail 原因：Cookie 过期清除、域名标签长度/非 ASCII/中间空格、锁定期间格式非法请求等范围内规则缺少用例
- 没有误 pass

该样本关闭“正常宽文档审查 fail 路径未覆盖”缺口。

## 4. 剩余未关闭项

1. 默认分支仍为 `main`，需有权限的人切到 `master`
2. 阶段 D 实施继续禁止

D0 结论已落库，宽文档正常 fail 样本已补。默认分支未切换前，不进入阶段 D 实施。

## 请你判断

1. D0 正式结论落库是否可以接受？
2. `wf-d0-wide-fail` 是否足以关闭宽文档正常 fail 覆盖缺口？
3. 默认分支未切换是否继续作为阶段 D 实施的唯一仓库前置条件？
4. 在默认分支切换前，是否继续禁止阶段 D 实施？
