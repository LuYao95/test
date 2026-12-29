from __future__ import annotations

import threading
import time
from pathlib import Path

import pytest

from orchestrator.errors import WorkflowParallelConfigError, WorkflowParallelError
from orchestrator.human import ScriptedHumanGateway
from orchestrator.parallel import run_parallel
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator
from orchestrator.workflow_parallel import (
    load_workflow_parallel_mode,
    run_independent_steps,
)


def _runtime(workspace: dict[str, Path], mode: str | None = None) -> Runtime:
    kwargs = {
        "mock": True,
        "human": ScriptedHumanGateway(),
        "artifacts_root": workspace["artifacts"],
        "audit_path": workspace["audit"],
        "idempotency_path": workspace["idempotency"],
    }
    if mode is not None:
        kwargs["workflow_parallel"] = mode
    return Runtime(**kwargs)


def test_default_mode_is_serial(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MAS_WORKFLOW_PARALLEL", raising=False)
    assert load_workflow_parallel_mode() == "serial"


def test_explicit_serial_not_polluted_by_parallel_env(
    workspace: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MAS_WORKFLOW_PARALLEL", "parallel")
    runtime = _runtime(workspace, mode="serial")
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-serial-explicit")
    assert result["state"] == "COMPLETED"
    assert runtime.workflow_parallel == "serial"
    events = workspace["audit"].read_text(encoding="utf-8")
    assert "same_workflow_parallel_step" not in events


def test_default_serial_mock_loop_still_completes(
    workspace: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("MAS_WORKFLOW_PARALLEL", raising=False)
    runtime = _runtime(workspace)
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-serial-default")
    assert result["state"] == "COMPLETED"
    assert runtime.workflow_parallel == "serial"


def test_parallel_mode_completes_same_workflow(
    workspace: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MAS_WORKFLOW_PARALLEL", "parallel")
    runtime = _runtime(workspace)
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-parallel-loop")
    assert result["state"] == "COMPLETED"
    assert runtime.workflow_parallel == "parallel"
    workflow_dir = workspace["artifacts"] / "wf-parallel-loop"
    assert (workflow_dir / "final_report.json").exists()
    events = workspace["audit"].read_text(encoding="utf-8")
    assert "same_workflow_parallel_step" in events


def test_parallel_independent_steps_overlap_in_same_workflow() -> None:
    started: list[float] = []
    lock = threading.Lock()

    def _step(name: str) -> str:
        with lock:
            started.append(time.time())
        time.sleep(0.2)
        return name

    begin = time.time()
    results = run_independent_steps(
        "wf-overlap",
        [("write-a", lambda: _step("a")), ("write-b", lambda: _step("b"))],
        mode="parallel",
    )
    elapsed = time.time() - begin
    assert sorted(results) == ["a", "b"]
    assert elapsed < 0.35
    assert abs(started[0] - started[1]) < 0.15


def test_serial_independent_steps_do_not_overlap() -> None:
    def _step(name: str) -> str:
        time.sleep(0.15)
        return name

    begin = time.time()
    results = run_independent_steps(
        "wf-serial-steps",
        [("write-a", lambda: _step("a")), ("write-b", lambda: _step("b"))],
        mode="serial",
    )
    elapsed = time.time() - begin
    assert results == ["a", "b"]
    assert elapsed >= 0.28


def test_parallel_failure_raises_and_does_not_fallback_to_serial() -> None:
    calls: list[str] = []

    def _ok() -> str:
        calls.append("ok")
        return "ok"

    def _boom() -> str:
        calls.append("boom")
        raise RuntimeError("parallel step failed")

    with pytest.raises(WorkflowParallelError, match="parallel step failed"):
        run_independent_steps(
            "wf-parallel-fail",
            [("ok", _ok), ("boom", _boom)],
            mode="parallel",
        )
    assert "ok" in calls
    assert "boom" in calls


def test_unsupported_mode_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAS_WORKFLOW_PARALLEL", "auto")
    with pytest.raises(WorkflowParallelConfigError, match="unsupported"):
        load_workflow_parallel_mode()


def test_parallel_mode_keeps_idempotency_timeout_and_artifacts(
    workspace: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MAS_WORKFLOW_PARALLEL", "parallel")
    runtime = _runtime(workspace)
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-parallel-iso")
    assert result["state"] == "COMPLETED"
    assert runtime.idempotency.seen("wf-parallel-iso", "missing-message") is False
    workflow_dir = workspace["artifacts"] / "wf-parallel-iso"
    assert (workflow_dir / "req_review" / "rr-001.json").exists()
    assert (workflow_dir / "case_set" / "cs-001-v1.json").exists()
    recovered = runtime.timeout.tick()
    assert recovered == []


def test_distinct_workflow_runner_still_works_when_parallel_enabled(
    workspace: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MAS_WORKFLOW_PARALLEL", "parallel")
    results = run_parallel(
        [
            {
                "doc_path": str(workspace["doc"]),
                "workflow_id": "wf-par-keep-a",
                "artifacts_root": str(workspace["artifacts"]),
                "audit_path": str(workspace["audit"]),
                "idempotency_path": str(workspace["idempotency"]),
                "mock": True,
            },
            {
                "doc_path": str(workspace["doc"]),
                "workflow_id": "wf-par-keep-b",
                "artifacts_root": str(workspace["artifacts"]),
                "audit_path": str(workspace["audit"]),
                "idempotency_path": str(workspace["idempotency"]),
                "mock": True,
            },
        ],
        max_workers=2,
    )
    by_id = {item["workflow_id"]: item for item in results}
    assert by_id["wf-par-keep-a"]["state"] == "COMPLETED"
    assert by_id["wf-par-keep-b"]["state"] == "COMPLETED"
    assert by_id["wf-par-keep-a"]["pid"] != by_id["wf-par-keep-b"]["pid"]
