from __future__ import annotations

from pathlib import Path

import pytest

from orchestrator.human import ScriptedHumanGateway
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


@pytest.fixture
def workspace(tmp_path: Path) -> dict[str, Path]:
    artifacts = tmp_path / "artifacts"
    logs = tmp_path / "logs"
    artifacts.mkdir()
    logs.mkdir()
    return {
        "root": tmp_path,
        "artifacts": artifacts,
        "audit": logs / "audit.jsonl",
        "idempotency": logs / "idempotency.sqlite",
        "doc": Path(__file__).resolve().parent.parent / "examples" / "sample_doc.md",
    }


@pytest.fixture
def runtime(workspace: dict[str, Path]) -> Runtime:
    return Runtime(
        mock=True,
        human=ScriptedHumanGateway(),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )


@pytest.fixture
def orchestrator(runtime: Runtime) -> Orchestrator:
    return Orchestrator(runtime)
