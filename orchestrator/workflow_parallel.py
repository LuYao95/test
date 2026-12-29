from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Callable

from orchestrator.errors import WorkflowParallelConfigError, WorkflowParallelError

ALLOWED_MODES = {"serial", "parallel"}
Step = tuple[str, Callable[[], Any]]


def load_workflow_parallel_mode(explicit: str | None = None) -> str:
    raw = explicit if explicit is not None else os.environ.get("MAS_WORKFLOW_PARALLEL")
    mode = (raw or "serial").strip().lower() or "serial"
    if mode not in ALLOWED_MODES:
        raise WorkflowParallelConfigError(f"unsupported MAS_WORKFLOW_PARALLEL: {mode}")
    return mode


def run_independent_steps(
    workflow_id: str,
    steps: list[Step],
    *,
    mode: str | None = None,
    audit: Any = None,
) -> list[Any]:
    resolved = load_workflow_parallel_mode(mode)
    if not steps:
        return []
    if resolved == "serial" or len(steps) == 1:
        results = []
        for name, fn in steps:
            results.append(_run_step(workflow_id, name, fn, resolved, audit))
        return results

    results: list[Any] = [None] * len(steps)
    errors: list[str] = []
    with ThreadPoolExecutor(max_workers=len(steps)) as pool:
        future_map = {
            pool.submit(_run_step, workflow_id, name, fn, resolved, audit): index
            for index, (name, fn) in enumerate(steps)
        }
        for future in as_completed(future_map):
            index = future_map[future]
            try:
                results[index] = future.result()
            except Exception as exc:
                errors.append(f"{steps[index][0]}: {exc}")
    if errors:
        raise WorkflowParallelError(
            f"same-workflow parallel failed for {workflow_id}: {'; '.join(errors)}"
        )
    return results


def _run_step(
    workflow_id: str,
    name: str,
    fn: Callable[[], Any],
    mode: str,
    audit: Any,
) -> Any:
    if audit is not None and mode == "parallel":
        audit.write(
            "same_workflow_parallel_step",
            workflow_id=workflow_id,
            step=name,
            mode=mode,
        )
    try:
        return fn()
    except WorkflowParallelError:
        raise
    except Exception as exc:
        if mode == "parallel":
            raise WorkflowParallelError(
                f"same-workflow parallel failed for {workflow_id}: {name}: {exc}"
            ) from exc
        raise
