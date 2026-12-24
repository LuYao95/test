# 阶段 D0 评审材料

请评审 `docs/d0-phase-d-design.md`。本文只提交评审输入和实现侧建议结论，不代表评审已经通过。阶段 D 实施尚未开始。

日期：2026-12-24  
运行时基线：`mvp-0.3.4-real-hardening` / `a7bd9a8`

## 1. 评审输入

- `docs/d0-phase-d-design.md`
- `docs/implementation-status.md`
- `docs/p1-stability-result.md`
- `docs/deepseek-034-evidence.md`

## 2. 实现侧建议的评审结论

建议结论：**有条件通过，不可实施。**

理由：设计范围已覆盖隔离、幂等键、人类队列、存储替换、可调度超时、回滚权限、迁移兼容和 CI 门槛；但覆盖缺口和仓库卫生项尚未全部关闭。

## 3. D 实施前置条件

以下全部满足前，不进入 D 实施：

1. D0 评审通过或有条件通过，且条件已关闭
2. 公开仓库默认分支与实际代码分支一致，或 README 已明确默认查看方式
3. 证据文档已提交，工作区干净
4. 宽文档负向覆盖缺口已记录，并决定是否补正常审查 fail 样本
5. 真实集成测试继续手动，或受控 CI 条件已满足
6. 不把单文档波动直接复制到多文档并行

## 4. 分阶段范围

- D0：只评审，不实施
- D1：若评审通过，优先做多 workflow 隔离和 `workflow_id + message_id` 幂等键
- 其后才考虑人类队列 Web/IM、存储替换、可调度超时

当前不实施：多 workflow 并行、Web/IM、Redis/S3、可调度超时。

## 5. 回滚方案

- 工件只追加版本
- 回滚单位是 workflow
- 已完成 workflow 不自动重开
- 运行时基线回退到 `mvp-0.3.4-real-hardening` / `a7bd9a8`
- 旧 tag 不移动

## 6. 覆盖缺口

`wf-034-wide` 因编写两次把 `Passw0rd` 标成 9 位，长度检查拒绝后升级：

```json
{
  "workflow_id": "wf-034-wide",
  "state": "COMPLETED",
  "req_review_status": "partial",
  "generation_status": null,
  "verdict": null,
  "human_decision": "resolve",
  "revision_attempt": 0
}
```

它证明没有误 pass，但没有覆盖“正常宽文档审查 fail”路径。此前 `wf-p1-wide-1` 曾走到审查 fail 后升级，可作为对照，但不能替代这次回归缺口。

## 7. 其他必须写入评审结论的约束

- 真实集成测试继续手动门禁，不默认进 CI
- `--auto-human` 测试专用
- trace / `raw_output` 不入库
- 公开仓库默认分支目前仍是 `main`，代码在 `master`
- `--auto-human`、真实 LLM 波动、单进程超时仍是已知限制

## 8. 请评审给出

1. 通过 / 有条件通过 / 退回
2. D 实施前置条件是否完整
3. 是否必须先补一条正常宽文档审查 fail 样本
4. 默认分支应切到 `master`，还是把 `master` 同步到 `main`
5. 评审通过前是否继续禁止阶段 D 实施
