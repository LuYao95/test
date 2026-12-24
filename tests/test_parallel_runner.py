from __future__ import annotations

import json
from pathlib import Path

import pytest

from orchestrator.errors import WorkflowExistsError
from orchestrator.idempotency import IdempotencyStore
from orchestrator.parallel import run_parallel


def _job(workspace: dict[str, Path], workflow_id: str) -> dict[str, str]:
    return {
        "doc_path": str(workspace["doc"]),
        "workflow_id": workflow_id,
        "artifacts_root": str(workspace["artifacts"]),
        "audit_path": str(workspace["audit"]),
        "idempotency_path": str(workspace["idempotency"]),
        "mock": True,
    }


def test_parallel_runner_isolates_two_workflows(workspace: dict[str, Path]) -> None:
    results = run_parallel(
        [_job(workspace, "wf-par-a"), _job(workspace, "wf-par-b")],
        max_workers=2,
    )
    by_id = {item["workflow_id"]: item for item in results}
    assert by_id["wf-par-a"]["state"] == "COMPLETED"
    assert by_id["wf-par-b"]["state"] == "COMPLETED"
    assert (workspace["artifacts"] / "wf-par-a" / "final_report.json").exists()
    assert (workspace["artifacts"] / "wf-par-b" / "final_report.json").exists()

    events = [
        json.loads(line)
        for line in workspace["audit"].read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    ids = {item.get("workflow_id") for item in events}
    assert "wf-par-a" in ids
    assert "wf-par-b" in ids
    assert all(
        item.get("workflow_id") in {"wf-par-a", "wf-par-b"}
        for item in events
        if item.get("workflow_id")
    )

    store = IdempotencyStore(workspace["idempotency"])
    assert store.seen("wf-par-a", "msg-shared-parallel") is False
    store.mark("wf-par-a", "msg-shared-parallel")
    store.mark("wf-par-b", "msg-shared-parallel")
    assert store.seen("wf-par-a", "msg-shared-parallel") is True
    assert store.seen("wf-par-b", "msg-shared-parallel") is True


def test_parallel_runner_rejects_duplicate_workflow_id(workspace: dict[str, Path]) -> None:
    with pytest.raises(WorkflowExistsError, match="wf-par-dup"):
        run_parallel(
            [_job(workspace, "wf-par-dup"), _job(workspace, "wf-par-dup")],
            max_workers=2,
        )


def test_parallel_runner_rejects_existing_workflow_id(workspace: dict[str, Path]) -> None:
    first = run_parallel([_job(workspace, "wf-par-reuse")], max_workers=1)
    assert first[0]["state"] == "COMPLETED"
    with pytest.raises(WorkflowExistsError, match="wf-par-reuse"):
        run_parallel([_job(workspace, "wf-par-reuse")], max_workers=1)
