from __future__ import annotations

import json
from pathlib import Path

import pytest

from llm.gateway import FakeLLMClient
from orchestrator.human import ScriptedHumanGateway
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator
from orchestrator.validator import SchemaValidationError, SchemaValidator
from tests.test_schema_validation import _valid_case_review


def _case_set() -> dict:
    return {
        "traceability_matrix": [
            {"requirement_id": "REQ-001", "case_ids": ["TC-001"]},
            {"requirement_id": "REQ-002", "case_ids": ["TC-002"]},
        ]
    }


def test_pass_missing_requirement_coverage_is_rejected() -> None:
    validator = SchemaValidator()
    review = _valid_case_review("pass")
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_review_coverage(review, _case_set())
    assert "REQ-002" in str(exc.value)


def test_pass_coverage_accepts_requirement_id_with_suffix() -> None:
    validator = SchemaValidator()
    review = _valid_case_review("pass")
    review["coverage_matrix"][0]["requirement_ref"] = "REQ-001 成功登录"
    review["coverage_matrix"].append(
        {
            "requirement_ref": "REQ-002 失败提示",
            "coverage_type": "negative",
            "case_ids": ["TC-002"],
            "status": "covered",
        }
    )
    validator.validate_review_coverage(review, _case_set())


def test_fail_return_item_missing_reason_is_rejected() -> None:
    validator = SchemaValidator()
    review = _valid_case_review("fail")
    review["return_items"][0]["reason"] = ""
    with pytest.raises(SchemaValidationError):
        validator.validate_agent_output("test_case_reviewer", review)


def test_full_real_trace_raw_output_still_passes_schema() -> None:
    validator = SchemaValidator()
    trace_dir = Path(__file__).resolve().parent.parent / "artifacts" / "wf-report-real" / "llm_traces"
    if not trace_dir.exists():
        pytest.skip("wf-report-real traces are not present")
    files = sorted(trace_dir.glob("*.json"))
    assert files
    for path in files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        raw = json.loads(payload["raw_output"])
        validator.validate_agent_output(payload["role"], raw)


def test_fake_llm_pass_path_reaches_final_acceptance(workspace: dict[str, Path]) -> None:
    review = {
        "schema_version": "1.0",
        "agent_role": "requirement_reviewer",
        "review_id": "rr-pass",
        "doc_ref": "doc",
        "overall_status": "clear",
        "issues": [],
        "blocking_count": 0,
        "major_count": 0,
        "minor_count": 0,
        "clarification_questions": [],
        "unverified_assumptions": [],
    }
    from tests.test_cpp_quality import _core_path_case_set

    case_set = _core_path_case_set()
    case_review = _valid_case_review("pass")
    case_review["reviewed_case_set_ref"] = "cases"
    case_review["coverage_matrix"][0]["case_ids"] = ["TC-001", "TC-002", "TC-003", "TC-004"]
    human = ScriptedHumanGateway()
    from tests.test_llm_gateway_contract import _config

    runtime = Runtime(
        mock=False,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        llm_client=FakeLLMClient([review, case_set, case_review]),
        llm_config=_config(),
    )
    doc = Path(__file__).resolve().parent.parent / "examples" / "sample_doc_pass.md"
    result = Orchestrator(runtime).run(str(doc), workflow_id="wf-fake-pass")
    assert result["state"] == "COMPLETED"
    assert result["case_review"]["verdict"] == "pass"
    assert result["human_decision"]["decision"] == "approve"
    assert human.calls == ["accept"]
    traces = list((workspace["artifacts"] / "wf-fake-pass" / "llm_traces").glob("*.json"))
    assert traces
    trace = json.loads(traces[0].read_text(encoding="utf-8"))
    assert trace["input_content_hashes"]
