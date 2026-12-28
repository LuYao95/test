from __future__ import annotations

import os
from pathlib import Path

import pytest

from llm.config import load_dotenv, load_llm_config
from llm.errors import LLMConfigError
from orchestrator.human import ScriptedHumanGateway
from orchestrator.integration_summary import (
    assert_summary_sanitized,
    build_integration_summary,
    write_integration_summary,
)
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def _require_integration() -> None:
    if os.environ.get("MAS_RUN_INTEGRATION") != "1":
        pytest.skip("set MAS_RUN_INTEGRATION=1 to run real LLM integration tests")
    load_dotenv()
    load_llm_config().require()


def _run_real_workflow(
    workspace: dict[str, Path],
    doc_name: str,
    workflow_id: str,
    *,
    escalation: str = "resolve",
) -> tuple[dict, dict]:
    runtime = Runtime(
        mock=False,
        human=ScriptedHumanGateway(escalation=escalation),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )
    result = Orchestrator(runtime).run(str(EXAMPLES / doc_name), workflow_id=workflow_id)
    summary = build_integration_summary(
        workflow_id,
        result,
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )
    write_integration_summary(workspace["root"] / f"{workflow_id}-summary.json", summary)
    summary_dir = os.environ.get("MAS_CI_SUMMARY_DIR")
    if summary_dir:
        write_integration_summary(Path(summary_dir) / f"{workflow_id}-summary.json", summary)
    secret = os.environ.get("MAS_LLM_API_KEY") or ""
    assert_summary_sanitized(summary, secret=secret)
    return result, summary


@pytest.mark.integration
def test_real_llm_missing_config_does_not_fallback_to_mock(monkeypatch) -> None:
    _require_integration()
    monkeypatch.setattr("llm.config.load_dotenv", lambda path=None: None)
    monkeypatch.delenv("MAS_LLM_API_KEY", raising=False)
    with pytest.raises(LLMConfigError) as exc:
        Runtime(mock=False, human=ScriptedHumanGateway())
    assert "不会回退到 Mock" in str(exc.value) or "缺少" in str(exc.value)


@pytest.mark.integration
def test_real_llm_clarification_closed_loop(workspace: dict[str, Path]) -> None:
    _require_integration()
    result, summary = _run_real_workflow(workspace, "sample_doc.md", "wf-real-clarify")
    assert result["state"] == "COMPLETED"
    assert summary["state"] == "COMPLETED"
    assert summary["human_decision"] in {"approve", "resolve"}
    assert (workspace["root"] / "wf-real-clarify-summary.json").exists()


@pytest.mark.integration
def test_real_llm_core_pass_closed_loop(workspace: dict[str, Path]) -> None:
    _require_integration()
    result, summary = _run_real_workflow(workspace, "sample_doc_pass.md", "wf-real-pass")
    assert result["state"] == "COMPLETED"
    assert summary["verdict"] in {"pass", "fail", "needs_human"}
    assert summary["human_decision"] in {"approve", "resolve"}
    assert summary["missed_defect"]["determinable"] is False


@pytest.mark.integration
def test_real_llm_wide_doc_fail_or_escalate_closed_loop(workspace: dict[str, Path]) -> None:
    _require_integration()
    result, summary = _run_real_workflow(workspace, "sample_doc_wide.md", "wf-real-wide")
    assert result["state"] == "COMPLETED"
    assert summary["revision_attempt"] >= 0
    if summary["verdict"] == "fail":
        assert summary["revision_attempt"] >= 1 or summary["human_decision"] == "resolve"
    audit = workspace["audit"].read_text(encoding="utf-8")
    secret = os.environ.get("MAS_LLM_API_KEY") or ""
    if secret:
        assert secret not in audit
        assert secret not in (workspace["root"] / "wf-real-wide-summary.json").read_text(encoding="utf-8")
