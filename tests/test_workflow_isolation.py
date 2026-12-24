from __future__ import annotations

from pathlib import Path

import pytest

from orchestrator.errors import WorkflowExistsError
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def test_two_workflows_keep_artifacts_audit_and_bus_isolated(
    orchestrator: Orchestrator,
    runtime: Runtime,
    workspace: dict[str, Path],
) -> None:
    first = orchestrator.run(str(workspace["doc"]), workflow_id="wf-iso-a")
    second = orchestrator.run(str(workspace["doc"]), workflow_id="wf-iso-b")

    assert first["state"] == "COMPLETED"
    assert second["state"] == "COMPLETED"
    assert first["workflow_id"] == "wf-iso-a"
    assert second["workflow_id"] == "wf-iso-b"
    assert first["correlation_id"] == "corr-wf-iso-a"
    assert second["correlation_id"] == "corr-wf-iso-b"

    dir_a = workspace["artifacts"] / "wf-iso-a"
    dir_b = workspace["artifacts"] / "wf-iso-b"
    assert (dir_a / "final_report.json").exists()
    assert (dir_b / "final_report.json").exists()
    assert (dir_a / "doc" / "v1" / "product_doc.md").exists()
    assert (dir_b / "doc" / "v1" / "product_doc.md").exists()

    events_a = runtime.audit.events_for("wf-iso-a")
    events_b = runtime.audit.events_for("wf-iso-b")
    assert events_a
    assert events_b
    assert all(item["workflow_id"] == "wf-iso-a" for item in events_a)
    assert all(item["workflow_id"] == "wf-iso-b" for item in events_b)

    history_a = runtime.bus.history_for("wf-iso-a")
    history_b = runtime.bus.history_for("wf-iso-b")
    assert history_a
    assert history_b
    assert all(item["workflow_id"] == "wf-iso-a" for item in history_a)
    assert all(item["workflow_id"] == "wf-iso-b" for item in history_b)


def test_existing_workflow_id_cannot_be_reused(
    orchestrator: Orchestrator,
    workspace: dict[str, Path],
) -> None:
    result = orchestrator.run(str(workspace["doc"]), workflow_id="wf-reuse")
    assert result["state"] == "COMPLETED"
    with pytest.raises(WorkflowExistsError, match="wf-reuse"):
        orchestrator.run(str(workspace["doc"]), workflow_id="wf-reuse")
