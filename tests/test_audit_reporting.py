from __future__ import annotations

import hashlib
import json
from pathlib import Path

from orchestrator.audit import AuditLog
from orchestrator.human import ScriptedHumanGateway
from orchestrator.reporting import build_summary_report, build_workflow_report
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def _file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _tree_digest(root: Path) -> dict[str, str]:
    digest = {}
    if not root.exists():
        return digest
    for path in sorted(root.rglob("*")):
        if path.is_file():
            digest[str(path.relative_to(root))] = _file_digest(path)
    return digest


def test_mock_workflow_report_matches_audit_replay(
    orchestrator: Orchestrator,
    runtime: Runtime,
    workspace: dict[str, Path],
) -> None:
    result = orchestrator.run(str(workspace["doc"]), workflow_id="wf-report-main")
    assert result["state"] == "COMPLETED"

    report = build_workflow_report(
        "wf-report-main",
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )
    events = runtime.audit.events_for("wf-report-main")
    decisions = [item["decision"] for item in events if item["event"] == "human_decision"]
    transitions = [item for item in events if item["event"] == "state_transition"]

    assert report["status"] == "ok"
    assert report["read_only"] is True
    assert report["stats"]["verdict_fail_count"] == 1
    assert report["stats"]["escalation_resolve_count"] == 0
    assert report["stats"]["retry_count"] == 0
    assert report["stats"]["revision_attempt"] == 1
    assert report["stats"]["first_fail_reasons"]
    assert any(item["category"] == "weak_case" for item in report["stats"]["first_fail_reasons"])
    assert report["stats"]["false_pass"]["determinable"] is True
    assert report["stats"]["false_pass"]["value"] is False
    assert report["stats"]["missed_defect"]["determinable"] is False
    assert report["stats"]["missed_defect"]["value"] is None
    assert report["replay"]["event_count"] == len(events)
    assert report["replay"]["human_decisions"] == decisions
    assert report["replay"]["first_transition_from"] == transitions[0]["from"]
    assert report["replay"]["last_transition_to"] == transitions[-1]["to"]
    assert "resolve" in decisions
    assert "approve" in decisions


def test_escalation_resolve_and_false_reject_are_counted(workspace: dict[str, Path]) -> None:
    human = ScriptedHumanGateway(escalation="resolve")
    runtime = Runtime(
        mock=True,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        reviewer_always_fail=True,
    )
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-report-escalate")
    assert result["state"] == "COMPLETED"
    assert result["revision_attempt"] == 3

    report = build_workflow_report(
        "wf-report-escalate",
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )
    events = AuditLog(workspace["audit"]).events_for("wf-report-escalate")
    assert report["stats"]["verdict_fail_count"] == 3
    assert report["stats"]["escalation_resolve_count"] == 1
    assert report["stats"]["revision_attempt"] == 3
    assert report["stats"]["false_reject"]["determinable"] is True
    assert report["stats"]["false_reject"]["value"] is True
    assert report["replay"]["event_count"] == len(events)
    assert report["replay"]["human_decisions"] == [
        item["decision"] for item in events if item["event"] == "human_decision"
    ]


def test_timeout_retry_count_comes_from_audit(workspace: dict[str, Path]) -> None:
    audit = AuditLog(workspace["audit"])
    audit.write("agent_timeout", workflow_id="wf-report-retry", retry_count=1, attempts=2)
    audit.write("llm_call", workflow_id="wf-report-retry", retry_count=2, role="test_case_writer")
    (workspace["artifacts"] / "wf-report-retry").mkdir()

    report = build_workflow_report(
        "wf-report-retry",
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )
    assert report["stats"]["retry_count"] == 3
    assert report["stats"]["retry_breakdown"] == {"agent_timeout": 1, "llm_call": 2}


def test_corrupt_and_missing_audit_degrade_without_crash(workspace: dict[str, Path]) -> None:
    workflow_dir = workspace["artifacts"] / "wf-report-degraded" / "case_review"
    workflow_dir.mkdir(parents=True)
    (workflow_dir / "crv-001.json").write_text(
        json.dumps(
            {
                "review_id": "crv-001",
                "verdict": "fail",
                "gaps": [{"gap_type": "weak_case", "detail": "missing unlock step"}],
                "return_items": [{"target_type": "case", "reason": "missing unlock step"}],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    workspace["audit"].write_text(
        "\n".join(
            [
                json.dumps({"event": "state_transition", "workflow_id": "wf-report-degraded", "from": "INIT", "to": "DOC_INGESTED"}),
                "{not-json",
                json.dumps({"workflow_id": "wf-report-degraded", "note": "old record without event"}),
                json.dumps({"event": "human_decision", "workflow_id": "wf-other", "decision": "resolve"}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    report = build_workflow_report(
        "wf-report-degraded",
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )
    assert report["status"] == "degraded"
    assert report["sources"]["skipped_audit_lines"] == 1
    assert report["stats"]["verdict_fail_count"] == 1
    assert report["replay"]["event_count"] == 2
    assert report["stats"]["first_fail_reasons"][0]["reason"] == "missing unlock step"

    missing = build_workflow_report(
        "wf-report-degraded",
        audit_path=workspace["audit"].with_name("missing-audit.jsonl"),
        artifacts_root=workspace["artifacts"],
    )
    assert missing["status"] == "degraded"
    assert "audit log missing" in missing["degraded_reasons"]
    assert missing["stats"]["verdict_fail_count"] == 1


def test_report_is_read_only(
    orchestrator: Orchestrator,
    workspace: dict[str, Path],
) -> None:
    orchestrator.run(str(workspace["doc"]), workflow_id="wf-report-readonly")
    before_audit = _file_digest(workspace["audit"])
    before_artifacts = _tree_digest(workspace["artifacts"] / "wf-report-readonly")

    build_workflow_report(
        "wf-report-readonly",
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )

    assert _file_digest(workspace["audit"]) == before_audit
    assert _tree_digest(workspace["artifacts"] / "wf-report-readonly") == before_artifacts


def test_summary_keeps_workflow_isolation(
    orchestrator: Orchestrator,
    workspace: dict[str, Path],
) -> None:
    orchestrator.run(str(workspace["doc"]), workflow_id="wf-report-a")
    other = Runtime(
        mock=True,
        human=ScriptedHumanGateway(),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )
    Orchestrator(other).run(str(workspace["doc"]), workflow_id="wf-report-b")

    summary = build_summary_report(
        ["wf-report-a", "wf-report-b"],
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )
    assert summary["workflow_count"] == 2
    assert summary["revision_attempt_distribution"] == {"1": 2}
    ids = [item["workflow_id"] for item in summary["workflows"]]
    assert ids == ["wf-report-a", "wf-report-b"]
    assert summary["workflows"][0]["replay"]["event_count"] == summary["workflows"][1]["replay"]["event_count"]


def test_false_pass_is_determinable_when_final_acceptance_rejects(workspace: dict[str, Path]) -> None:
    review_dir = workspace["artifacts"] / "wf-report-false-pass" / "case_review"
    review_dir.mkdir(parents=True)
    (review_dir / "crv-001.json").write_text(
        json.dumps({"review_id": "crv-001", "verdict": "pass", "gaps": [], "return_items": []}),
        encoding="utf-8",
    )
    audit = AuditLog(workspace["audit"])
    audit.write(
        "state_transition",
        workflow_id="wf-report-false-pass",
        **{"from": "CASE_REVIEW_RUNNING", "to": "AWAITING_FINAL_ACCEPTANCE"},
    )
    audit.human_decision("wf-report-false-pass", "corr-1", {"decision_id": "hd-1", "decision": "reject", "notes": "missed case"})

    report = build_workflow_report(
        "wf-report-false-pass",
        audit_path=workspace["audit"],
        artifacts_root=workspace["artifacts"],
    )
    assert report["stats"]["false_pass"]["determinable"] is True
    assert report["stats"]["false_pass"]["value"] is True
    assert report["stats"]["missed_defect"]["determinable"] is False
    assert report["stats"]["missed_defect"]["value"] is None


def test_cli_prints_json_report(orchestrator: Orchestrator, workspace: dict[str, Path], capsys) -> None:
    from orchestrator.report import main
    import sys

    orchestrator.run(str(workspace["doc"]), workflow_id="wf-report-cli")
    argv = sys.argv
    sys.argv = [
        "orchestrator.report",
        "--workflow-id",
        "wf-report-cli",
        "--audit",
        str(workspace["audit"]),
        "--artifacts",
        str(workspace["artifacts"]),
    ]
    try:
        main()
    finally:
        sys.argv = argv
    payload = json.loads(capsys.readouterr().out)
    assert payload["workflow_id"] == "wf-report-cli"
    assert payload["stats"]["verdict_fail_count"] == 1
