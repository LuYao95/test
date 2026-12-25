from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from orchestrator.reporting import build_workflow_report

SENSITIVE_MARKERS = ("raw_output", "MAS_LLM_API_KEY", "api_key", "llm_traces")


def build_integration_summary(
    workflow_id: str,
    result: Dict[str, Any],
    *,
    audit_path: Path,
    artifacts_root: Path,
) -> Dict[str, Any]:
    report = build_workflow_report(
        workflow_id,
        audit_path=audit_path,
        artifacts_root=artifacts_root,
    )
    summary = {
        "workflow_id": workflow_id,
        "state": result.get("state"),
        "verdict": (result.get("case_review") or {}).get("verdict"),
        "human_decision": (result.get("human_decision") or {}).get("decision"),
        "revision_attempt": result.get("revision_attempt", 0),
        "req_review_status": (result.get("req_review") or {}).get("overall_status"),
        "false_pass": report["stats"]["false_pass"],
        "false_reject": report["stats"]["false_reject"],
        "missed_defect": report["stats"]["missed_defect"],
    }
    assert_summary_sanitized(summary)
    return summary


def write_integration_summary(path: Path, summary: Dict[str, Any]) -> Path:
    assert_summary_sanitized(summary)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def assert_summary_sanitized(summary: Dict[str, Any], secret: str = "") -> None:
    blob = json.dumps(summary, ensure_ascii=False)
    for marker in SENSITIVE_MARKERS:
        if marker in blob:
            raise AssertionError(f"integration summary contains sensitive marker: {marker}")
    if secret and secret in blob:
        raise AssertionError("integration summary contains API key")
