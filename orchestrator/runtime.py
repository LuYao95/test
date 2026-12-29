from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional
from uuid import uuid4

import yaml

from llm.config import LLMConfig, load_llm_config
from llm.gateway import ChatClient, LLMGateway, OpenAICompatibleClient
from orchestrator.artifacts import create_artifact_store
from orchestrator.audit import AuditLog
from orchestrator.bus import InMemoryBus
from orchestrator.human import HumanGateway
from orchestrator.idempotency import create_idempotency_store
import os
import time

from orchestrator.mock_agents import MockAgents
from orchestrator.paths import CONFIG_DIR
from orchestrator.real_agents import RealAgents
from orchestrator.timeout import create_timeout_scheduler
from orchestrator.validator import SchemaValidator
from orchestrator.workflow_parallel import load_workflow_parallel_mode


def load_config() -> dict[str, Any]:
    with (CONFIG_DIR / "orchestrator.yaml").open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    return data.get("orchestrator", data)


@dataclass
class Runtime:
    mock: bool = True
    human: HumanGateway | None = None
    artifacts_root: Path | None = None
    audit_path: Path | None = None
    idempotency_path: Path | None = None
    timeout_path: Path | None = None
    workflow_parallel: str | None = None
    reviewer_always_fail: bool = False
    llm_client: Optional[ChatClient] = None
    llm_config: Optional[LLMConfig] = None
    validator: SchemaValidator = field(default_factory=SchemaValidator)
    artifacts: Any = field(init=False)
    audit: AuditLog = field(init=False)
    bus: InMemoryBus = field(default_factory=InMemoryBus)
    idempotency: Any = field(init=False)
    agents: Any = field(init=False)
    gateway: Optional[LLMGateway] = field(init=False, default=None)
    timeout: Any = field(init=False)
    config: dict[str, Any] = field(default_factory=load_config)

    def __post_init__(self) -> None:
        self.workflow_parallel = load_workflow_parallel_mode(self.workflow_parallel)
        self.artifacts = create_artifact_store(self.artifacts_root)
        self.audit = AuditLog(self.audit_path)
        self.idempotency = create_idempotency_store(self.idempotency_path)
        timeout_path = self.timeout_path
        if timeout_path is None and self.idempotency_path is not None:
            timeout_path = Path(self.idempotency_path).with_name("timeouts.sqlite")
        elif timeout_path is None and self.audit_path is not None:
            timeout_path = Path(self.audit_path).with_name("timeouts.sqlite")
        self.timeout = create_timeout_scheduler(
            float(self.config.get("state_timeout_seconds", 600)),
            path=timeout_path,
        )
        if self.mock:
            agents = MockAgents(reviewer_always_fail=self.reviewer_always_fail)
            slow_seconds = float(os.environ.get("MAS_SLOW_AGENT_SECONDS") or 0)
            if slow_seconds > 0:
                original = agents.requirement_reviewer

                def _slow_review(doc_ref: str, doc_text: str, workflow_id: str = "") -> dict[str, Any]:
                    time.sleep(slow_seconds)
                    return original(doc_ref, doc_text, workflow_id=workflow_id)

                agents.requirement_reviewer = _slow_review  # type: ignore[method-assign]
            self.agents = agents
            self.gateway = None
            return

        config = self.llm_config or load_llm_config()
        if self.llm_client is None:
            config.require()
            self.llm_client = OpenAICompatibleClient(config)
        elif not config.models.get("requirement_reviewer"):
            config.models = {
                "requirement_reviewer": "fake-requirement-reviewer",
                "test_case_writer": "fake-test-case-writer",
                "test_case_reviewer": "fake-test-case-reviewer",
            }
        self.llm_config = config
        self.gateway = LLMGateway(
            client=self.llm_client,
            config=config,
            validator=self.validator,
            artifacts=self.artifacts,
            audit=self.audit,
        )
        self.agents = RealAgents(self.gateway)

    def new_workflow_id(self) -> str:
        return f"wf-{uuid4().hex[:10]}"
