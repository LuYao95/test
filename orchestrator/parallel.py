from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from orchestrator.errors import WorkflowExistsError
from orchestrator.human import ScriptedHumanGateway
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def run_workflow_job(job: dict[str, Any]) -> dict[str, Any]:
    runtime = None
    try:
        runtime = Runtime(
            mock=bool(job.get("mock", True)),
            human=ScriptedHumanGateway(),
            artifacts_root=Path(job["artifacts_root"]),
            audit_path=Path(job["audit_path"]),
            idempotency_path=Path(job["idempotency_path"]),
        )
        if job.get("state_timeout_seconds") is not None:
            runtime.config["state_timeout_seconds"] = float(job["state_timeout_seconds"])
            runtime.timeout.timeout_seconds = float(job["state_timeout_seconds"])
        if job.get("timeout_retries") is not None:
            runtime.config["timeout_retries"] = int(job["timeout_retries"])
        if float(job.get("slow_review_seconds") or 0) > 0:
            import time

            original = runtime.agents.requirement_reviewer
            delay = float(job["slow_review_seconds"])

            def _slow_review(doc_ref: str, doc_text: str, workflow_id: str = "") -> dict[str, Any]:
                time.sleep(delay)
                return original(doc_ref, doc_text, workflow_id=workflow_id)

            runtime.agents.requirement_reviewer = _slow_review
        result = Orchestrator(runtime).run(job["doc_path"], workflow_id=job["workflow_id"])
        bus_history = list(runtime.bus.history)
        runtime.artifacts.write_json(job["workflow_id"], "bus_history.json", bus_history, version="1")
        return {
            "workflow_id": result["workflow_id"],
            "state": result["state"],
            "correlation_id": result.get("correlation_id"),
            "pid": os.getpid(),
            "bus_workflow_ids": [item.get("workflow_id") for item in bus_history],
            "error": "",
        }
    except Exception as exc:
        return {
            "workflow_id": job["workflow_id"],
            "state": "FAILED",
            "correlation_id": f"corr-{job['workflow_id']}",
            "pid": os.getpid(),
            "bus_workflow_ids": [
                item.get("workflow_id") for item in (runtime.bus.history if runtime is not None else [])
            ],
            "error": f"{type(exc).__name__}: {exc}",
        }


def run_parallel(
    jobs: list[dict[str, Any]],
    max_workers: int | None = None,
) -> list[dict[str, Any]]:
    workflow_ids = [job["workflow_id"] for job in jobs]
    if len(workflow_ids) != len(set(workflow_ids)):
        duplicated = sorted({item for item in workflow_ids if workflow_ids.count(item) > 1})
        raise WorkflowExistsError(",".join(duplicated))
    workers = max_workers or min(len(jobs), 4) or 1
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(run_workflow_job, jobs))


def mark_idempotency_job(payload: dict[str, Any]) -> dict[str, Any]:
    from orchestrator.idempotency import IdempotencyStore

    store = IdempotencyStore(Path(payload["path"]))
    store.mark(payload["workflow_id"], payload["message_id"])
    return {
        "workflow_id": payload["workflow_id"],
        "message_id": payload["message_id"],
        "seen": store.seen(payload["workflow_id"], payload["message_id"]),
        "pid": os.getpid(),
    }


def write_audit_job(payload: dict[str, Any]) -> dict[str, Any]:
    from orchestrator.audit import AuditLog

    audit = AuditLog(Path(payload["path"]))
    for index in range(int(payload["count"])):
        audit.write("parallel_probe", workflow_id=payload["workflow_id"], index=index)
    return {"workflow_id": payload["workflow_id"], "pid": os.getpid()}


def claim_workflow_job(payload: dict[str, Any]) -> dict[str, Any]:
    from orchestrator.artifacts import ArtifactStore
    from orchestrator.errors import WorkflowExistsError

    store = ArtifactStore(Path(payload["root"]))
    try:
        store.claim_workflow(payload["workflow_id"])
        return {"workflow_id": payload["workflow_id"], "claimed": True, "pid": os.getpid(), "error": ""}
    except WorkflowExistsError as exc:
        return {
            "workflow_id": payload["workflow_id"],
            "claimed": False,
            "pid": os.getpid(),
            "error": str(exc),
        }
