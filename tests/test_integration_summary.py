from __future__ import annotations

from pathlib import Path

from orchestrator.integration_summary import (
    assert_summary_sanitized,
    build_integration_summary,
    write_integration_summary,
)
from orchestrator.state_machine import Orchestrator
from orchestrator.runtime import Runtime


def test_integration_summary_from_mock_workflow_is_sanitized(
    orchestrator: Orchestrator,
    runtime: Runtime,
    workspace: dict[str, Path],
) -> None:
    result = orchestrator.run(str(workspace["doc"]), workflow_id="wf-summary-sanitize")
    summary = build_integration_summary(
        "wf-summary-sanitize",
        result,
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )
    path = write_integration_summary(workspace["root"] / "summary.json", summary)
    text = path.read_text(encoding="utf-8")
    assert summary["workflow_id"] == "wf-summary-sanitize"
    assert summary["state"] == "COMPLETED"
    assert "raw_output" not in text
    assert "llm_traces" not in text
    assert "MAS_LLM_API_KEY" not in text
    assert_summary_sanitized(summary, secret="should-not-appear")
