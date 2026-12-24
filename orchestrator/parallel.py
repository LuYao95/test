from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from orchestrator.errors import WorkflowExistsError
from orchestrator.human import ScriptedHumanGateway
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def run_workflow_job(job: dict[str, Any]) -> dict[str, Any]:
    runtime = Runtime(
        mock=bool(job.get("mock", True)),
        human=ScriptedHumanGateway(),
        artifacts_root=Path(job["artifacts_root"]),
        audit_path=Path(job["audit_path"]),
        idempotency_path=Path(job["idempotency_path"]),
    )
    result = Orchestrator(runtime).run(job["doc_path"], workflow_id=job["workflow_id"])
    return {
        "workflow_id": result["workflow_id"],
        "state": result["state"],
        "correlation_id": result.get("correlation_id"),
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
