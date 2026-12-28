from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "controlled-real-llm-integration.yml"


def _workflow() -> dict:
    data = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    if "on" not in data and True in data:
        data["on"] = data.pop(True)
    return data


def test_controlled_ci_workflow_exists() -> None:
    assert WORKFLOW.is_file()


def test_controlled_ci_only_manual_or_scheduled() -> None:
    trigger = _workflow()["on"]
    assert set(trigger) == {"workflow_dispatch", "schedule"}
    assert "pull_request" not in trigger
    assert "push" not in trigger
    assert "pull_request_target" not in trigger


def test_controlled_ci_failure_does_not_block_merge() -> None:
    job = _workflow()["jobs"]["controlled-real-llm"]
    assert job["continue-on-error"] is True


def test_controlled_ci_uses_secrets_and_disables_raw_trace() -> None:
    steps = _workflow()["jobs"]["controlled-real-llm"]["steps"]
    run_step = next(step for step in steps if step.get("name") == "Run controlled real LLM integration tests")
    env = run_step["env"]
    assert env["MAS_RUN_INTEGRATION"] == "1"
    assert env["MAS_LLM_API_KEY"] == "${{ secrets.MAS_LLM_API_KEY }}"
    assert env["MAS_LLM_BASE_URL"] == "${{ secrets.MAS_LLM_BASE_URL }}"
    assert env["MAS_LLM_TRACE_RAW_OUTPUT"] == "false"
    blob = WORKFLOW.read_text(encoding="utf-8")
    assert "MAS_LLM_API_KEY:" in blob
    assert "sk-" not in blob


def test_controlled_ci_uploads_only_sanitized_summaries() -> None:
    steps = _workflow()["jobs"]["controlled-real-llm"]["steps"]
    upload = next(step for step in steps if step.get("name") == "Upload sanitized summaries only")
    assert upload["with"]["path"] == "logs/controlled_ci/*.json"
    blob = WORKFLOW.read_text(encoding="utf-8")
    assert "artifacts/" not in blob
    assert "llm_traces" not in blob
    assert "raw_output" not in blob


def test_controlled_ci_runs_only_real_integration_file() -> None:
    steps = _workflow()["jobs"]["controlled-real-llm"]["steps"]
    run_step = next(step for step in steps if step.get("name") == "Run controlled real LLM integration tests")
    assert "tests/test_real_llm_integration.py" in run_step["run"]
    assert "tests/ -v" not in run_step["run"]
