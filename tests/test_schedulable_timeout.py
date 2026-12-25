from __future__ import annotations

import sqlite3
import time
from pathlib import Path

from orchestrator.human import ScriptedHumanGateway
from orchestrator.parallel import run_parallel
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator
from orchestrator.timeout import TimeoutScheduler
from tests.test_timeout import SlowReviewer


def test_timeout_schema_records_state_and_heartbeat_fields(tmp_path: Path) -> None:
    path = tmp_path / "timeouts.sqlite"
    scheduler = TimeoutScheduler(30, path=path)
    scheduler.enter("wf-schema-timeout", "REQ_REVIEW_RUNNING")
    scheduler.heartbeat("wf-schema-timeout")
    with sqlite3.connect(path) as conn:
        columns = {row[1] for row in conn.execute("PRAGMA table_info(timeout_registrations)").fetchall()}
        row = conn.execute(
            """
            SELECT workflow_id, state, started_at, heartbeat_at
            FROM timeout_registrations
            WHERE workflow_id = ? AND state = ?
            """,
            ("wf-schema-timeout", "REQ_REVIEW_RUNNING"),
        ).fetchone()
    assert columns == {"workflow_id", "state", "started_at", "heartbeat_at"}
    assert row is not None
    assert row[0] == "wf-schema-timeout"
    assert row[1] == "REQ_REVIEW_RUNNING"
    assert float(row[3]) >= float(row[2])


def test_same_state_timeouts_do_not_clear_each_other(tmp_path: Path) -> None:
    path = tmp_path / "timeouts.sqlite"
    scheduler = TimeoutScheduler(30, path=path)
    scheduler.enter("wf-state-a", "REQ_REVIEW_RUNNING")
    scheduler.enter("wf-state-b", "REQ_REVIEW_RUNNING")
    scheduler.leave("wf-state-a")

    recovered = TimeoutScheduler(30, path=path)
    assert "wf-state-a" not in recovered.running
    assert recovered.running["wf-state-b"]["state"] == "REQ_REVIEW_RUNNING"


def test_timeout_registration_survives_new_scheduler_instance(tmp_path: Path) -> None:
    path = tmp_path / "timeouts.sqlite"
    first = TimeoutScheduler(30, path=path)
    first.enter("wf-persist-timeout", "REQ_REVIEW_RUNNING")
    first.heartbeat("wf-persist-timeout")

    second = TimeoutScheduler(30, path=path)
    assert "wf-persist-timeout" in second.running
    assert second.running["wf-persist-timeout"]["state"] == "REQ_REVIEW_RUNNING"


def test_restart_tick_does_not_restore_retry_count_or_rerun_agent(tmp_path: Path) -> None:
    path = tmp_path / "timeouts.sqlite"
    first = TimeoutScheduler(0.01, path=path)
    first.enter("wf-restart-retry", "REQ_REVIEW_RUNNING")
    time.sleep(0.02)

    recovered = TimeoutScheduler(0.01, path=path)
    expired = recovered.tick()
    assert expired[0]["workflow_id"] == "wf-restart-retry"
    assert "attempt" not in recovered.running["wf-restart-retry"]
    assert recovered.running["wf-restart-retry"]["state"] == "REQ_REVIEW_RUNNING"


def test_restart_recovers_and_ticks_expired_registration(tmp_path: Path) -> None:
    path = tmp_path / "timeouts.sqlite"
    first = TimeoutScheduler(0.01, path=path)
    first.enter("wf-recover-timeout", "CASE_GEN_RUNNING")
    time.sleep(0.02)

    recovered = TimeoutScheduler(0.01, path=path)
    expired = recovered.tick()
    assert expired
    assert expired[0]["workflow_id"] == "wf-recover-timeout"
    assert expired[0]["state"] == "CASE_GEN_RUNNING"


def test_timeout_leave_clears_persisted_registration(tmp_path: Path) -> None:
    path = tmp_path / "timeouts.sqlite"
    scheduler = TimeoutScheduler(30, path=path)
    scheduler.enter("wf-leave-timeout", "REQ_REVIEW_RUNNING")
    scheduler.leave("wf-leave-timeout")

    recovered = TimeoutScheduler(30, path=path)
    assert "wf-leave-timeout" not in recovered.running
    assert recovered.tick() == []


def test_parallel_timeout_does_not_pollute_sibling_workflow(workspace: dict[str, Path]) -> None:
    jobs = [
        {
            "doc_path": str(workspace["doc"]),
            "workflow_id": "wf-to-slow",
            "artifacts_root": str(workspace["artifacts"]),
            "audit_path": str(workspace["audit"]),
            "idempotency_path": str(workspace["idempotency"]),
            "mock": True,
            "state_timeout_seconds": 0.05,
            "timeout_retries": 1,
            "slow_review_seconds": 0.2,
        },
        {
            "doc_path": str(workspace["doc"]),
            "workflow_id": "wf-to-fast",
            "artifacts_root": str(workspace["artifacts"]),
            "audit_path": str(workspace["audit"]),
            "idempotency_path": str(workspace["idempotency"]),
            "mock": True,
        },
    ]
    results = run_parallel(jobs, max_workers=2)
    by_id = {item["workflow_id"]: item for item in results}
    assert by_id["wf-to-fast"]["state"] == "COMPLETED"
    assert by_id["wf-to-slow"]["state"] == "COMPLETED"
    assert (workspace["artifacts"] / "wf-to-fast" / "final_report.json").exists()
    audit = workspace["audit"].read_text(encoding="utf-8")
    assert "wf-to-slow" in audit
    assert "agent_timeout" in audit
    timeout_lines = [line for line in audit.splitlines() if "agent_timeout" in line]
    assert timeout_lines
    assert all("wf-to-slow" in line for line in timeout_lines)
    assert all("wf-to-fast" not in line for line in timeout_lines)


def test_timed_out_workflow_id_cannot_be_reused(workspace: dict[str, Path]) -> None:
    human = ScriptedHumanGateway(escalation="resolve")
    runtime = Runtime(
        mock=True,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )
    runtime.config["state_timeout_seconds"] = 0.05
    runtime.config["timeout_retries"] = 1
    runtime.timeout.timeout_seconds = 0.05
    runtime.agents = SlowReviewer()
    first = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-timeout-reuse")
    assert first["state"] == "COMPLETED"
    retry = run_parallel(
        [
            {
                "doc_path": str(workspace["doc"]),
                "workflow_id": "wf-timeout-reuse",
                "artifacts_root": str(workspace["artifacts"]),
                "audit_path": str(workspace["audit"]),
                "idempotency_path": str(workspace["idempotency"]),
                "mock": True,
            }
        ],
        max_workers=1,
    )
    assert retry[0]["state"] == "FAILED"
    assert "WorkflowExistsError" in retry[0]["error"]
