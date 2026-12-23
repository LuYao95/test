from __future__ import annotations

from typing import Any, Protocol
from uuid import uuid4

from orchestrator.audit import utc_now


class HumanGateway(Protocol):
    def clarify(self, workflow_id: str, questions: list[str], issues: list[dict[str, Any]]) -> dict[str, Any]:
        ...

    def accept(self, workflow_id: str, review: dict[str, Any]) -> dict[str, Any]:
        ...

    def escalate(self, workflow_id: str, reason: str, artifact_refs: list[dict[str, str]]) -> dict[str, Any]:
        ...


def build_decision(
    workflow_id: str,
    decision: str,
    notes: str,
    answered_issue_ids: list[str] | None = None,
) -> dict[str, Any]:
    payload = {
        "decision_id": f"hd-{uuid4().hex[:8]}",
        "workflow_id": workflow_id,
        "decision": decision,
        "notes": notes,
        "decided_at": utc_now(),
    }
    if answered_issue_ids is not None:
        payload["answered_issue_ids"] = answered_issue_ids
    return payload


class CliHumanGateway:
    def clarify(self, workflow_id: str, questions: list[str], issues: list[dict[str, Any]]) -> dict[str, Any]:
        print("\n[人类门禁] 阻塞性需求澄清")
        for issue in issues:
            print(f"- {issue['issue_id']} [{issue['severity']}] {issue['description']}")
        answers = []
        for index, question in enumerate(questions, start=1):
            answer = input(f"Q{index}. {question}\n> ").strip()
            answers.append(f"{question} => {answer or '未回答'}")
        notes = "\n".join(answers) if answers else "无澄清问题"
        return {
            "decision": build_decision(
                workflow_id,
                "resolve",
                notes,
                answered_issue_ids=[issue["issue_id"] for issue in issues],
            ),
            "answers": answers,
        }

    def accept(self, workflow_id: str, review: dict[str, Any]) -> dict[str, Any]:
        print("\n[人类门禁] 最终验收")
        print(f"verdict={review.get('verdict')} review_id={review.get('review_id')}")
        raw = input("请输入 approve / reject / revise: ").strip().lower() or "approve"
        if raw not in {"approve", "reject", "revise"}:
            raw = "revise"
        notes = input("备注（可空）: ").strip()
        return {"decision": build_decision(workflow_id, raw, notes)}

    def escalate(self, workflow_id: str, reason: str, artifact_refs: list[dict[str, str]]) -> dict[str, Any]:
        print("\n[人类门禁] 异常裁决")
        print(f"原因: {reason}")
        for ref in artifact_refs:
            print(f"- {ref['type']}: {ref['ref']}@v{ref['version']}")
        raw = input("请输入 resolve / revise: ").strip().lower() or "resolve"
        if raw not in {"resolve", "revise"}:
            raw = "resolve"
        notes = input("备注（可空）: ").strip()
        return {"decision": build_decision(workflow_id, raw, notes)}


DEFAULT_CLARIFICATION_RULES = [
    (("连续失败", "锁定", "失败次数", "解锁"), "连续失败 5 次后锁定账户 15 分钟，到期自动解锁。"),
    (("提示", "密码错误", "邮箱不存在", "文案"), "失败时统一提示“邮箱或密码错误”，不区分具体原因。"),
    (("校验", "格式", "空格", "大小写", "密码长度"), "邮箱需符合常规格式且不区分大小写，首尾空格去除；密码长度 8-32，不能为空。"),
    (("首页", "会话", "凭证", "成功"), "登录成功后进入 /home，并建立有效期 2 小时的会话。"),
    (("不存在", "禁用", "未激活"), "账号不存在、禁用或未激活时统一提示“邮箱或密码错误”，不建立会话。"),
]


def answer_clarification_question(question: str, index: int, provided: list[str] | None) -> str:
    if provided:
        if index < len(provided):
            return provided[index]
        return provided[-1]
    for keywords, answer in DEFAULT_CLARIFICATION_RULES:
        if any(keyword in question for keyword in keywords):
            return answer
    return "该问题已由产品确认，可按常规安全默认实现，并在用例中标记假设。"


class ScriptedHumanGateway:
    def __init__(
        self,
        clarification_answers: list[str] | None = None,
        acceptance: str = "approve",
        escalation: str = "resolve",
    ) -> None:
        self.clarification_answers = clarification_answers
        self.acceptance = acceptance
        self.escalation = escalation
        self.calls: list[str] = []

    def clarify(self, workflow_id: str, questions: list[str], issues: list[dict[str, Any]]) -> dict[str, Any]:
        self.calls.append("clarify")
        answers = []
        for index, question in enumerate(questions):
            answer = answer_clarification_question(question, index, self.clarification_answers)
            answers.append(f"{question} => {answer}")
        return {
            "decision": build_decision(
                workflow_id,
                "resolve",
                "\n".join(answers),
                answered_issue_ids=[issue["issue_id"] for issue in issues],
            ),
            "answers": answers,
        }

    def accept(self, workflow_id: str, review: dict[str, Any]) -> dict[str, Any]:
        self.calls.append("accept")
        return {"decision": build_decision(workflow_id, self.acceptance, "scripted acceptance")}

    def escalate(self, workflow_id: str, reason: str, artifact_refs: list[dict[str, str]]) -> dict[str, Any]:
        self.calls.append("escalate")
        return {"decision": build_decision(workflow_id, self.escalation, reason)}
