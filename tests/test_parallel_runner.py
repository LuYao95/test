from __future__ import annotations

import json
import sqlite3
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pytest

from orchestrator.errors import WorkflowExistsError
from orchestrator.idempotency import IdempotencyStore
from orchestrator.parallel import (
    claim_workflow_job,
    mark_idempotency_job,
    run_parallel,
    write_audit_job,
)


def _job(workspace: dict[str, Path], workflow_id: str, doc_path: str | None = None) -> dict[str, str]:
    return {
        "doc_path": doc_path or str(workspace["doc"]),
        "workflow_id": workflow_id,
        "artifacts_root": str(workspace["artifacts"]),
        "audit_path": str(workspace["audit"]),
        "idempotency_path": str(workspace["idempotency"]),
        "mock": True,
    }


def test_parallel_runner_uses_distinct_processes_and_isolates_two_workflows(
    workspace: dict[str, Path],
) -> None:
    results = run_parallel(
        [_job(workspace, "wf-par-a"), _job(workspace, "wf-par-b")],
        max_workers=2,
    )
    by_id = {item["workflow_id"]: item for item in results}
    assert by_id["wf-par-a"]["state"] == "COMPLETED"
    assert by_id["wf-par-b"]["state"] == "COMPLETED"
    assert by_id["wf-par-a"]["pid"] != by_id["wf-par-b"]["pid"]
    assert by_id["wf-par-a"]["correlation_id"] == "corr-wf-par-a"
    assert by_id["wf-par-b"]["correlation_id"] == "corr-wf-par-b"

    dir_a = workspace["artifacts"] / "wf-par-a"
    dir_b = workspace["artifacts"] / "wf-par-b"
    assert (dir_a / "final_report.json").exists()
    assert (dir_b / "final_report.json").exists()
    assert not (dir_a / "wf-par-b").exists()
    assert not (dir_b / "wf-par-a").exists()

    bus_a = json.loads((dir_a / "bus_history.json").read_text(encoding="utf-8"))
    bus_b = json.loads((dir_b / "bus_history.json").read_text(encoding="utf-8"))
    assert bus_a and bus_b
    assert all(item.get("workflow_id") == "wf-par-a" for item in bus_a)
    assert all(item.get("workflow_id") == "wf-par-b" for item in bus_b)
    assert set(by_id["wf-par-a"]["bus_workflow_ids"]) == {"wf-par-a"}
    assert set(by_id["wf-par-b"]["bus_workflow_ids"]) == {"wf-par-b"}

    events = [
        json.loads(line)
        for line in workspace["audit"].read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    events_a = [item for item in events if item.get("workflow_id") == "wf-par-a"]
    events_b = [item for item in events if item.get("workflow_id") == "wf-par-b"]
    assert events_a and events_b
    transitions_a = [item for item in events_a if item.get("event") == "state_transition"]
    transitions_b = [item for item in events_b if item.get("event") == "state_transition"]
    assert transitions_a[0]["from"] == "INIT"
    assert transitions_a[-1]["to"] == "COMPLETED"
    assert transitions_b[0]["from"] == "INIT"
    assert transitions_b[-1]["to"] == "COMPLETED"

    with sqlite3.connect(workspace["idempotency"]) as conn:
        rows = conn.execute(
            "SELECT workflow_id, COUNT(*) FROM seen_messages GROUP BY workflow_id"
        ).fetchall()
    counts = {workflow_id: count for workflow_id, count in rows}
    assert counts.get("wf-par-a", 0) > 0
    assert counts.get("wf-par-b", 0) > 0


def test_parallel_same_message_id_accepted_across_workflows(workspace: dict[str, Path]) -> None:
    IdempotencyStore(workspace["idempotency"])
    payloads = [
        {
            "path": str(workspace["idempotency"]),
            "workflow_id": "wf-par-msg-a",
            "message_id": "msg-shared-parallel",
        },
        {
            "path": str(workspace["idempotency"]),
            "workflow_id": "wf-par-msg-b",
            "message_id": "msg-shared-parallel",
        },
    ]
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(mark_idempotency_job, payloads))
    assert {item["workflow_id"] for item in results} == {"wf-par-msg-a", "wf-par-msg-b"}
    assert all(item["seen"] is True for item in results)
    assert results[0]["pid"] != results[1]["pid"]
    store = IdempotencyStore(workspace["idempotency"])
    assert store.seen("wf-par-msg-a", "msg-shared-parallel") is True
    assert store.seen("wf-par-msg-b", "msg-shared-parallel") is True
    store.mark("wf-par-msg-a", "msg-shared-parallel")
    assert store.seen("wf-par-msg-a", "msg-shared-parallel") is True


def test_sqlite_concurrent_marks_do_not_raise_lock_errors(workspace: dict[str, Path]) -> None:
    IdempotencyStore(workspace["idempotency"])
    payloads = [
        {
            "path": str(workspace["idempotency"]),
            "workflow_id": f"wf-sql-{index}",
            "message_id": f"msg-sql-{index}",
        }
        for index in range(8)
    ]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(mark_idempotency_job, payloads))
    assert len(results) == 8
    assert all(item["seen"] is True for item in results)
    with sqlite3.connect(workspace["idempotency"]) as conn:
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        count = conn.execute("SELECT COUNT(*) FROM seen_messages").fetchone()[0]
    assert str(mode).lower() == "wal"
    assert count == 8


def test_audit_concurrent_writes_remain_parseable(workspace: dict[str, Path]) -> None:
    payloads = [
        {"path": str(workspace["audit"]), "workflow_id": "wf-audit-a", "count": 20},
        {"path": str(workspace["audit"]), "workflow_id": "wf-audit-b", "count": 20},
    ]
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(write_audit_job, payloads))
    assert results[0]["pid"] != results[1]["pid"]
    lines = [line for line in workspace["audit"].read_text(encoding="utf-8").splitlines() if line.strip()]
    records = [json.loads(line) for line in lines]
    assert len(records) == 40
    assert sum(1 for item in records if item["workflow_id"] == "wf-audit-a") == 20
    assert sum(1 for item in records if item["workflow_id"] == "wf-audit-b") == 20


def test_workflow_claim_is_exclusive_under_process_race(workspace: dict[str, Path]) -> None:
    payloads = [
        {"root": str(workspace["artifacts"]), "workflow_id": "wf-claim-race"},
        {"root": str(workspace["artifacts"]), "workflow_id": "wf-claim-race"},
    ]
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(claim_workflow_job, payloads))
    claimed = [item for item in results if item["claimed"] is True]
    rejected = [item for item in results if item["claimed"] is False]
    assert len(claimed) == 1
    assert len(rejected) == 1
    assert "wf-claim-race" in rejected[0]["error"]
    assert (workspace["artifacts"] / "wf-claim-race").exists()


def test_parallel_runner_rejects_duplicate_workflow_id(workspace: dict[str, Path]) -> None:
    with pytest.raises(WorkflowExistsError, match="wf-par-dup"):
        run_parallel(
            [_job(workspace, "wf-par-dup"), _job(workspace, "wf-par-dup")],
            max_workers=2,
        )


def test_parallel_runner_rejects_existing_workflow_id(workspace: dict[str, Path]) -> None:
    first = run_parallel([_job(workspace, "wf-par-reuse")], max_workers=1)
    assert first[0]["state"] == "COMPLETED"
    second = run_parallel([_job(workspace, "wf-par-reuse")], max_workers=1)
    assert second[0]["state"] == "FAILED"
    assert "WorkflowExistsError" in second[0]["error"]
    assert (workspace["artifacts"] / "wf-par-reuse" / "final_report.json").exists()


def test_parallel_failure_keeps_sibling_result_and_does_not_reuse_failed_id(
    workspace: dict[str, Path],
) -> None:
    missing = str(workspace["root"] / "missing-doc.md")
    results = run_parallel(
        [_job(workspace, "wf-par-ok"), _job(workspace, "wf-par-bad", doc_path=missing)],
        max_workers=2,
    )
    by_id = {item["workflow_id"]: item for item in results}
    assert by_id["wf-par-ok"]["state"] == "COMPLETED"
    assert by_id["wf-par-bad"]["state"] == "FAILED"
    assert (workspace["artifacts"] / "wf-par-ok" / "final_report.json").exists()
    retry = run_parallel([_job(workspace, "wf-par-bad")], max_workers=1)
    assert retry[0]["state"] == "FAILED"
    assert "WorkflowExistsError" in retry[0]["error"]
