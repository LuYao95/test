from __future__ import annotations

import os
from pathlib import Path

import pytest

from orchestrator.human import ScriptedHumanGateway
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    skip_integration = pytest.mark.skip(reason="set MAS_RUN_INTEGRATION=1 to run real LLM integration tests")
    skip_s3 = pytest.mark.skip(reason="set MAS_RUN_S3_INTEGRATION=1 to run real S3 integration tests")
    skip_redis = pytest.mark.skip(reason="set MAS_RUN_REDIS_INTEGRATION=1 to run real Redis integration tests")
    run_integration = os.environ.get("MAS_RUN_INTEGRATION") == "1"
    run_s3 = os.environ.get("MAS_RUN_S3_INTEGRATION") == "1"
    run_redis = os.environ.get("MAS_RUN_REDIS_INTEGRATION") == "1"
    for item in items:
        if "integration" in item.keywords and not run_integration:
            item.add_marker(skip_integration)
        if "s3_integration" in item.keywords and not run_s3:
            item.add_marker(skip_s3)
        if "redis_integration" in item.keywords and not run_redis:
            item.add_marker(skip_redis)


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
