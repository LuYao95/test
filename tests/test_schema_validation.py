from __future__ import annotations

import pytest

from orchestrator.validator import SchemaValidationError, SchemaValidator


@pytest.fixture
def validator() -> SchemaValidator:
    return SchemaValidator()


def _valid_review() -> dict:
    return {
        "schema_version": "1.0",
        "agent_role": "requirement_reviewer",
        "review_id": "rr-001",
        "doc_ref": "artifacts/wf/doc/v1/product_doc.md",
        "overall_status": "blocked",
        "issues": [
            {
                "issue_id": "iss-001",
                "severity": "blocker",
                "location": "验收标准",
                "description": "锁定策略未定义",
                "impact": "无法编写边界用例",
                "suggested_clarification": "失败多少次锁定？",
            }
        ],
        "blocking_count": 1,
        "major_count": 0,
        "minor_count": 0,
        "clarification_questions": ["失败多少次锁定？"],
        "unverified_assumptions": [],
    }


def _valid_case_review(verdict: str = "pass") -> dict:
    payload = {
        "schema_version": "1.0",
        "agent_role": "test_case_reviewer",
        "review_id": "crv-001",
        "reviewed_case_set_ref": "artifacts/wf/case_set/cs-001-v1.json",
        "doc_ref": "artifacts/wf/doc/v1/product_doc.md",
        "verdict": verdict,
        "coverage_matrix": [
            {
                "requirement_ref": "REQ-001",
                "coverage_type": "normal",
                "case_ids": ["TC-REQ-001-001"],
                "status": "covered",
            }
        ],
        "gaps": [],
        "defects": [],
        "redundancies": [],
        "return_items": [],
        "human_escalation_reason": None,
    }
    if verdict == "fail":
        payload["return_items"] = [
            {
                "target_type": "case",
                "target_id": "TC-REQ-001-002",
                "reason": "缺少解锁步骤",
                "suggested_fix": "补充解锁后登录",
            }
        ]
    return payload


def test_valid_requirement_review_passes(validator: SchemaValidator) -> None:
    validator.validate_agent_output("requirement_reviewer", _valid_review())


def test_requirement_review_rejects_extra_fields(validator: SchemaValidator) -> None:
    payload = _valid_review()
    payload["cases"] = []
    with pytest.raises(SchemaValidationError):
        validator.validate_agent_output("requirement_reviewer", payload)


def test_pass_with_empty_coverage_matrix_is_rejected(validator: SchemaValidator) -> None:
    payload = _valid_case_review("pass")
    payload["coverage_matrix"] = []
    with pytest.raises(SchemaValidationError):
        validator.validate_agent_output("test_case_reviewer", payload)


def test_fail_with_empty_return_items_is_rejected(validator: SchemaValidator) -> None:
    payload = _valid_case_review("fail")
    payload["return_items"] = []
    with pytest.raises(SchemaValidationError):
        validator.validate_agent_output("test_case_reviewer", payload)


def test_envelope_requires_payload_fields(validator: SchemaValidator) -> None:
    envelope = {
        "schema_version": "1.0",
        "message_id": "msg-1",
        "workflow_id": "wf-1",
        "correlation_id": "corr-1",
        "event_type": "req_review.completed",
        "source": "requirement_reviewer",
        "target": "orchestrator",
        "occurred_at": "2026-12-22T10:15:00Z",
        "attempt": 0,
        "requires_human": False,
        "artifact_refs": [],
        "payload": {"review_id": "rr-001"},
    }
    with pytest.raises(SchemaValidationError):
        validator.validate_envelope(envelope)
