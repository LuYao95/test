from __future__ import annotations

import json
from pathlib import Path

import pytest

from llm.gateway import FakeLLMClient
from orchestrator.human import (
    ClarificationInvalid,
    ScriptedHumanGateway,
    answer_clarification_question,
    validate_clarification_answers,
)
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator
from tests.test_llm_gateway_contract import _config
from tests.test_schema_validation import _valid_case_review


def test_unmatched_auto_human_question_returns_empty() -> None:
    assert answer_clarification_question("今天天气怎么样？", 0, None) == ""


def test_redirect_question_gets_specific_answer() -> None:
    answer = answer_clarification_question(
        "回跳目标是否允许查询串、片段、编码斜杠、反斜杠、路径穿越？",
        0,
        None,
    )
    assert "回跳" in answer
    assert "查询串" in answer


def test_auto_human_answers_count_question_specifically() -> None:
    answer = answer_clarification_question(
        "失败计数是否按规范化后的邮箱全局累计？是否跨会话、IP、设备共享？",
        0,
        None,
    )
    assert "失败计数" in answer
    assert "/home" not in answer


def test_mismatched_clarification_is_rejected() -> None:
    questions = [
        "失败计数是否跨会话共享？",
        "锁定期间再次失败是否延长锁定？",
    ]
    answers = [
        "失败计数是否跨会话共享？ => 登录成功后进入 /home，并建立有效期 2 小时的会话。",
        "锁定期间再次失败是否延长锁定？ => 登录成功后进入 /home，并建立有效期 2 小时的会话。",
    ]
    with pytest.raises(ClarificationInvalid):
        validate_clarification_answers(questions, answers, [{"issue_id": "ISS-001", "severity": "blocker"}])


def test_orchestrator_rejects_mismatched_auto_human(workspace: dict[str, Path]) -> None:
    human = ScriptedHumanGateway(
        clarification_answers=["登录成功后进入 /home，并建立有效期 2 小时的会话。"],
        escalation="resolve",
    )
    runtime = Runtime(
        mock=True,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-bad-clarify")
    assert result["state"] == "COMPLETED"
    assert result["agent_failed"] is True
    assert "clarification invalid" in (result.get("escalation_reason") or "")
    assert "escalate" in human.calls
    assert not (workspace["artifacts"] / "wf-bad-clarify" / "clarification" / "cr-001.json").exists()


def test_reviewer_receives_clarification_notes(workspace: dict[str, Path]) -> None:
    review = {
        "schema_version": "1.0",
        "agent_role": "requirement_reviewer",
        "review_id": "rr-pass",
        "doc_ref": "doc",
        "overall_status": "blocked",
        "issues": [
            {
                "issue_id": "ISS-001",
                "severity": "blocker",
                "location": "锁定",
                "description": "锁定策略未定义",
                "impact": "无法编写用例",
                "suggested_clarification": "请明确锁定策略",
            }
        ],
        "blocking_count": 1,
        "major_count": 0,
        "minor_count": 0,
        "clarification_questions": ["连续失败多少次后锁定？锁定多久？"],
        "unverified_assumptions": [],
    }
    case_set = {
        "schema_version": "1.0",
        "agent_role": "test_case_writer",
        "generation_status": "draft_ready",
        "doc_ref": "doc",
        "case_set_ref": "cases",
        "assumptions_used": [],
        "cases": [
            {
                "case_id": "TC-001",
                "title": "登录成功",
                "requirement_refs": ["REQ-001"],
                "priority": "P0",
                "coverage_type": "normal",
                "preconditions": ["账号存在"],
                "steps": ["输入正确邮箱和密码并提交"],
                "expected_results": ["进入 /home"],
                "test_data": ["email=user@example.com"],
                "assumption_flags": [],
            }
        ],
        "traceability_matrix": [{"requirement_id": "REQ-001", "case_ids": ["TC-001"]}],
        "coverage_summary": {"normal": 1, "boundary": 0, "negative": 0, "permission": 0, "other": 0},
    }
    case_review = _valid_case_review("pass")
    case_review["coverage_matrix"][0]["case_ids"] = ["TC-001"]
    client = FakeLLMClient([review, case_set, case_review])
    runtime = Runtime(
        mock=False,
        human=ScriptedHumanGateway(),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        llm_client=client,
        llm_config=_config(),
    )
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-review-clarify")
    assert result["state"] == "COMPLETED"
    reviewer_call = client.calls[-1]
    user_content = reviewer_call["messages"][1]["content"]
    assert "clarification_notes" in user_content
    assert "锁定" in user_content
