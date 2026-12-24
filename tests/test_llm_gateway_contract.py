from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

from llm.config import REQUIRED_ENV, LLMConfig, load_llm_config
from llm.errors import AgentOutputInvalid, LLMConfigError
from llm.gateway import FakeLLMClient, LLMGateway
from orchestrator.human import ScriptedHumanGateway
from orchestrator.paths import AGENTS_DIR
from orchestrator.run import main
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator
from orchestrator.validator import SchemaValidator
from tests.test_schema_validation import _valid_case_review, _valid_review


def _config() -> LLMConfig:
    return LLMConfig(
        provider="openai_compatible",
        base_url="http://example.invalid",
        api_key="test-key",
        models={
            "requirement_reviewer": "fake-requirement-reviewer",
            "test_case_writer": "fake-test-case-writer",
            "test_case_reviewer": "fake-test-case-reviewer",
        },
        timeout_seconds=5,
        max_retries=1,
        temperature=0,
        trace_raw_output=True,
    )


def _schema(role: str) -> dict:
    return json.loads((AGENTS_DIR / role / "schema.json").read_text(encoding="utf-8"))


def _gateway(tmp_path: Path, client: FakeLLMClient) -> LLMGateway:
    runtime = Runtime(
        mock=True,
        artifacts_root=tmp_path / "artifacts",
        audit_path=tmp_path / "logs" / "audit.jsonl",
        idempotency_path=tmp_path / "logs" / "idempotency.sqlite",
    )
    return LLMGateway(
        client=client,
        config=_config(),
        validator=SchemaValidator(),
        artifacts=runtime.artifacts,
        audit=runtime.audit,
    )


def test_valid_json_passes_schema(tmp_path: Path) -> None:
    client = FakeLLMClient([_valid_review()])
    gateway = _gateway(tmp_path, client)
    output = gateway.invoke(
        "requirement_reviewer",
        "prompt",
        {"doc_ref": "artifacts/wf/doc/v1/product_doc.md", "document": "doc"},
        _schema("requirement_reviewer"),
        "wf-llm-ok",
    )
    assert output["overall_status"] == "blocked"
    traces = list((tmp_path / "artifacts" / "wf-llm-ok" / "llm_traces").glob("*.json"))
    assert traces
    trace = json.loads(traces[0].read_text(encoding="utf-8"))
    assert trace["model"] == "fake-requirement-reviewer"
    assert trace["prompt_hash"]
    assert trace["retry_count"] == 0
    assert trace["validation_result"] == "passed"
    assert trace["input_content_hashes"]


def test_invalid_json_retries_then_succeeds(tmp_path: Path) -> None:
    client = FakeLLMClient(["not-json", _valid_review()])
    gateway = _gateway(tmp_path, client)
    output = gateway.invoke(
        "requirement_reviewer",
        "prompt",
        {"doc_ref": "doc", "document": "doc"},
        _schema("requirement_reviewer"),
        "wf-llm-retry",
    )
    assert output["agent_role"] == "requirement_reviewer"
    assert len(client.calls) == 2
    assert "上次输出未通过 Schema 校验" in client.calls[1]["messages"][-1]["content"]


def test_truncated_json_retry_asks_to_shorten_output(tmp_path: Path) -> None:
    client = FakeLLMClient(['{"schema_version":"1.0"', _valid_review()])
    gateway = _gateway(tmp_path, client)
    output = gateway.invoke(
        "requirement_reviewer",
        "prompt",
        {"doc_ref": "doc", "document": "doc"},
        _schema("requirement_reviewer"),
        "wf-llm-truncate",
    )
    assert output["agent_role"] == "requirement_reviewer"
    assert "缩短输出" in client.calls[1]["messages"][-1]["content"]


def test_two_invalid_outputs_raise_agent_output_invalid(tmp_path: Path) -> None:
    client = FakeLLMClient(["not-json", "still-bad"])
    gateway = _gateway(tmp_path, client)
    with pytest.raises(AgentOutputInvalid):
        gateway.invoke(
            "requirement_reviewer",
            "prompt",
            {"doc_ref": "doc", "document": "doc"},
            _schema("requirement_reviewer"),
            "wf-llm-fail",
        )


def test_orchestrator_escalates_after_invalid_agent_output(workspace: dict[str, Path]) -> None:
    human = ScriptedHumanGateway(escalation="resolve")
    runtime = Runtime(
        mock=False,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        llm_client=FakeLLMClient(["bad", "worse"]),
        llm_config=_config(),
    )
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-llm-escalate")
    assert result["state"] == "COMPLETED"
    assert result["agent_failed"] is True
    assert "escalate" in human.calls


def test_pass_with_empty_coverage_matrix_rejected_in_gateway(tmp_path: Path) -> None:
    payload = _valid_case_review("pass")
    payload["coverage_matrix"] = []
    client = FakeLLMClient([payload, payload])
    gateway = _gateway(tmp_path, client)
    with pytest.raises(AgentOutputInvalid):
        gateway.invoke(
            "test_case_reviewer",
            "prompt",
            {"doc_ref": "doc", "case_set_ref": "cases", "case_set": {}, "document": "doc"},
            _schema("test_case_reviewer"),
            "wf-llm-empty-matrix",
        )


def test_fail_with_empty_return_items_rejected_in_gateway(tmp_path: Path) -> None:
    payload = _valid_case_review("fail")
    payload["return_items"] = []
    client = FakeLLMClient([payload, payload])
    gateway = _gateway(tmp_path, client)
    with pytest.raises(AgentOutputInvalid):
        gateway.invoke(
            "test_case_reviewer",
            "prompt",
            {"doc_ref": "doc", "case_set_ref": "cases", "case_set": {}, "document": "doc"},
            _schema("test_case_reviewer"),
            "wf-llm-empty-return",
        )


def test_missing_real_llm_env_raises_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("llm.config.load_dotenv", lambda path=None: None)
    for name in REQUIRED_ENV:
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(LLMConfigError) as exc:
        load_llm_config().require()
    assert "不会回退到 Mock" in str(exc.value)


def test_cli_real_llm_missing_env_exits(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("orchestrator.run.load_dotenv", lambda path=None: None)
    monkeypatch.setattr("llm.config.load_dotenv", lambda path=None: None)
    for name in REQUIRED_ENV:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(sys, "argv", ["orchestrator.run", "--real-llm", "--auto-human"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "缺少环境变量" in err
    assert "Mock" in err


@pytest.mark.integration
def test_real_llm_integration_skipped_without_key() -> None:
    if os.environ.get("MAS_RUN_INTEGRATION") != "1":
        pytest.skip("set MAS_RUN_INTEGRATION=1 to run real LLM integration tests")
    config = load_llm_config()
    config.require()
