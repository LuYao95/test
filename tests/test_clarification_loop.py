from __future__ import annotations

from pathlib import Path

from orchestrator.human import ScriptedHumanGateway, answer_clarification_question
from orchestrator.mock_agents import MockAgents
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


class AlwaysBlockedWriter(MockAgents):
    def test_case_writer(self, doc_ref, case_set_ref, clarification_notes, assumptions, **kwargs):
        return {
            "schema_version": "1.0",
            "agent_role": "test_case_writer",
            "generation_status": "blocked_by_requirement",
            "doc_ref": doc_ref,
            "case_set_ref": case_set_ref,
            "assumptions_used": assumptions,
            "cases": [],
            "traceability_matrix": [{"requirement_id": "REQ-001", "case_ids": []}],
            "coverage_summary": {
                "normal": 0,
                "boundary": 0,
                "negative": 0,
                "permission": 0,
                "other": 0,
            },
        }


def test_scripted_answers_are_question_specific() -> None:
    first = answer_clarification_question("连续失败多少次后锁定？", 0, None)
    second = answer_clarification_question("密码错误时的提示文案是什么？", 1, None)
    assert "锁定" in first
    assert "提示" in second
    assert first != second
    count_answer = answer_clarification_question("失败计数是否跨会话共享？", 2, None)
    assert "失败计数" in count_answer
    assert "/home" not in count_answer


def test_blocked_writer_escalates_after_clarification_limit(workspace: dict[str, Path]) -> None:
    human = ScriptedHumanGateway(escalation="resolve")
    runtime = Runtime(
        mock=True,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )
    runtime.agents = AlwaysBlockedWriter()
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-clarify-limit")

    assert result["state"] == "COMPLETED"
    assert result["clarification_rounds"] == 2
    assert human.calls.count("clarify") == 2
    assert "escalate" in human.calls
    assert result.get("escalation_reason") == "clarification rounds exceeded"
