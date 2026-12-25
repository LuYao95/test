from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from orchestrator.locks import exclusive_file_lock
from orchestrator.paths import ARTIFACTS_DIR, LOGS_DIR

KNOWN_EVENTS = {
    "message",
    "human_decision",
    "state_transition",
    "agent_timeout",
    "state_timeout",
    "agent_output_invalid",
    "schema_validation_failed",
    "reasoning_rejected",
    "clarification_rejected",
    "duplicate_ignored",
    "llm_call",
    "parallel_probe",
}


def default_audit_path() -> Path:
    return LOGS_DIR / "audit.jsonl"


def default_artifacts_root() -> Path:
    return ARTIFACTS_DIR


def build_workflow_report(
    workflow_id: str,
    audit_path: Path | None = None,
    artifacts_root: Path | None = None,
) -> Dict[str, Any]:
    audit_file = Path(audit_path) if audit_path is not None else default_audit_path()
    artifacts = Path(artifacts_root) if artifacts_root is not None else default_artifacts_root()
    events, audit_meta = _read_audit_events(audit_file, workflow_id)
    reviews, review_meta = _read_case_reviews(artifacts, workflow_id)
    final_report, final_meta = _read_json_file(artifacts / workflow_id / "final_report.json")
    human_artifacts, human_meta = _read_human_decisions(artifacts, workflow_id)

    degraded_reasons: List[str] = []
    degraded_reasons.extend(audit_meta["degraded_reasons"])
    degraded_reasons.extend(review_meta["degraded_reasons"])
    degraded_reasons.extend(final_meta["degraded_reasons"])
    degraded_reasons.extend(human_meta["degraded_reasons"])

    fail_reviews = [item for item in reviews if item.get("verdict") == "fail"]
    pass_reviews = [item for item in reviews if item.get("verdict") == "pass"]
    revision_attempt, revision_source = _revision_attempt(final_report, fail_reviews, events)
    first_fail_reasons = _first_fail_reasons(fail_reviews)
    escalation_resolve_count = _escalation_resolve_count(events)
    retry_count, retry_breakdown = _retry_count(events)
    markers = _quality_markers(reviews, events, human_artifacts)

    replay = _replay_snapshot(events)
    status = "degraded" if degraded_reasons else "ok"
    if not events and not reviews and final_report is None:
        status = "degraded"
        if "workflow sources missing" not in degraded_reasons:
            degraded_reasons.append("workflow sources missing")

    return {
        "workflow_id": workflow_id,
        "status": status,
        "read_only": True,
        "degraded_reasons": degraded_reasons,
        "sources": {
            "audit_path": str(audit_file),
            "artifacts_root": str(artifacts),
            "audit_present": audit_meta["present"],
            "artifacts_present": (artifacts / workflow_id).exists(),
            "audit_events": len(events),
            "skipped_audit_lines": audit_meta["skipped_lines"],
            "case_reviews": len(reviews),
            "final_report_present": final_report is not None,
        },
        "stats": {
            "verdict_fail_count": len(fail_reviews),
            "verdict_pass_count": len(pass_reviews),
            "escalation_resolve_count": escalation_resolve_count,
            "retry_count": retry_count,
            "retry_breakdown": retry_breakdown,
            "revision_attempt": revision_attempt,
            "revision_attempt_source": revision_source,
            "revision_attempt_distribution": {str(revision_attempt): 1} if revision_attempt is not None else {},
            "first_fail_reasons": first_fail_reasons,
            "false_pass": markers["false_pass"],
            "false_reject": markers["false_reject"],
            "missed_defect": markers["missed_defect"],
        },
        "replay": replay,
        "limitations": [
            "审计 message 事件不含 verdict payload，fail 次数来自审查工件",
            "漏检没有独立金标准，默认不可判定",
            "本报表是本地只读汇总，不是生产监控或全量质量结论",
        ],
    }


def build_summary_report(
    workflow_ids: Optional[Iterable[str]] = None,
    audit_path: Path | None = None,
    artifacts_root: Path | None = None,
) -> Dict[str, Any]:
    audit_file = Path(audit_path) if audit_path is not None else default_audit_path()
    artifacts = Path(artifacts_root) if artifacts_root is not None else default_artifacts_root()
    ids = list(workflow_ids) if workflow_ids is not None else discover_workflow_ids(audit_file, artifacts)
    reports = [
        build_workflow_report(workflow_id, audit_path=audit_file, artifacts_root=artifacts)
        for workflow_id in ids
    ]
    distribution: Counter[str] = Counter()
    for report in reports:
        attempt = report["stats"]["revision_attempt"]
        if attempt is not None:
            distribution[str(attempt)] += 1
    return {
        "status": "degraded" if any(item["status"] != "ok" for item in reports) else "ok",
        "read_only": True,
        "workflow_count": len(reports),
        "revision_attempt_distribution": dict(sorted(distribution.items(), key=lambda item: int(item[0]))),
        "workflows": reports,
        "limitations": [
            "汇总只覆盖当前审计日志和 artifacts 中能发现的 workflow_id",
            "本报表是本地只读汇总，不是生产监控或全量质量结论",
        ],
    }


def discover_workflow_ids(audit_path: Path, artifacts_root: Path) -> List[str]:
    found = set()
    events, _meta = _read_audit_events(audit_path, workflow_id=None)
    for event in events:
        workflow_id = event.get("workflow_id")
        if workflow_id:
            found.add(str(workflow_id))
    if artifacts_root.exists():
        for path in artifacts_root.iterdir():
            if path.is_dir() and path.name not in {".gitkeep"}:
                found.add(path.name)
    return sorted(found)


def _read_audit_events(path: Path, workflow_id: Optional[str]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    meta = {"present": path.exists(), "skipped_lines": 0, "degraded_reasons": []}
    if not path.exists():
        meta["degraded_reasons"].append("audit log missing")
        return [], meta

    events: List[Dict[str, Any]] = []
    try:
        with exclusive_file_lock(path):
            raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        meta["degraded_reasons"].append(f"audit log unreadable: {exc}")
        return [], meta

    for index, line in enumerate(raw.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            meta["skipped_lines"] += 1
            meta["degraded_reasons"].append(f"audit line {index} is not valid JSON")
            continue
        if not isinstance(record, dict):
            meta["skipped_lines"] += 1
            meta["degraded_reasons"].append(f"audit line {index} is not an object")
            continue
        event_name = record.get("event")
        if event_name not in KNOWN_EVENTS:
            meta["degraded_reasons"].append(f"audit line {index} has unknown or old event {event_name!r}")
        if workflow_id is None or record.get("workflow_id") == workflow_id:
            events.append(record)
    return events, meta


def _read_case_reviews(artifacts_root: Path, workflow_id: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    meta = {"degraded_reasons": []}
    directory = artifacts_root / workflow_id / "case_review"
    if not directory.exists():
        return [], meta
    reviews: List[Dict[str, Any]] = []
    for path in sorted(directory.glob("*.json")):
        payload, file_meta = _read_json_file(path)
        meta["degraded_reasons"].extend(file_meta["degraded_reasons"])
        if isinstance(payload, dict):
            payload = dict(payload)
            payload["_artifact_name"] = path.name
            reviews.append(payload)
    reviews.sort(key=lambda item: str(item.get("review_id") or item.get("_artifact_name") or ""))
    return reviews, meta


def _read_human_decisions(artifacts_root: Path, workflow_id: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    meta = {"degraded_reasons": []}
    directory = artifacts_root / workflow_id / "human_decision"
    if not directory.exists():
        return [], meta
    decisions: List[Dict[str, Any]] = []
    for path in sorted(directory.glob("*.json")):
        payload, file_meta = _read_json_file(path)
        meta["degraded_reasons"].extend(file_meta["degraded_reasons"])
        if isinstance(payload, dict):
            decisions.append(payload)
    return decisions, meta


def _read_json_file(path: Path) -> Tuple[Optional[Any], Dict[str, Any]]:
    meta = {"degraded_reasons": []}
    if not path.exists():
        return None, meta
    try:
        return json.loads(path.read_text(encoding="utf-8")), meta
    except (OSError, json.JSONDecodeError) as exc:
        meta["degraded_reasons"].append(f"artifact unreadable: {path.name}: {exc}")
        return None, meta


def _revision_attempt(
    final_report: Optional[Any],
    fail_reviews: List[Dict[str, Any]],
    events: List[Dict[str, Any]],
) -> Tuple[Optional[int], str]:
    if isinstance(final_report, dict) and "revision_attempt" in final_report:
        try:
            return int(final_report.get("revision_attempt") or 0), "final_report"
        except (TypeError, ValueError):
            pass
    if fail_reviews:
        return len(fail_reviews), "fail_review_count"
    if events:
        return 0, "audit_fallback"
    return None, "unavailable"


def _first_fail_reasons(fail_reviews: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    if not fail_reviews:
        return []
    first = fail_reviews[0]
    reasons: List[Dict[str, str]] = []
    for gap in first.get("gaps") or []:
        if not isinstance(gap, dict):
            continue
        reasons.append(
            {
                "category": str(gap.get("gap_type") or "gap"),
                "reason": str(gap.get("detail") or gap.get("suggested_fix") or ""),
            }
        )
    for item in first.get("return_items") or []:
        if not isinstance(item, dict):
            continue
        reasons.append(
            {
                "category": str(item.get("target_type") or "return_item"),
                "reason": str(item.get("reason") or ""),
            }
        )
    if not reasons and first.get("human_escalation_reason"):
        reasons.append({"category": "needs_human", "reason": str(first.get("human_escalation_reason"))})
    return reasons


def _escalation_resolve_count(events: List[Dict[str, Any]]) -> int:
    awaiting_escalation_decision = False
    count = 0
    for event in events:
        if event.get("event") == "state_transition" and event.get("to") == "ESCALATED":
            awaiting_escalation_decision = True
            continue
        if event.get("event") == "message" and event.get("event_type") == "human_escalation.requested":
            awaiting_escalation_decision = True
            continue
        if event.get("event") != "human_decision":
            continue
        if awaiting_escalation_decision and event.get("decision") == "resolve":
            count += 1
        awaiting_escalation_decision = False
    return count


def _retry_count(events: List[Dict[str, Any]]) -> Tuple[int, Dict[str, int]]:
    timeout_retries = 0
    llm_retries = 0
    for event in events:
        if event.get("event") == "agent_timeout":
            timeout_retries += _as_int(event.get("retry_count"))
        elif event.get("event") == "llm_call":
            llm_retries += _as_int(event.get("retry_count"))
    return timeout_retries + llm_retries, {
        "agent_timeout": timeout_retries,
        "llm_call": llm_retries,
    }


def _quality_markers(
    reviews: List[Dict[str, Any]],
    events: List[Dict[str, Any]],
    human_artifacts: List[Dict[str, Any]],
) -> Dict[str, Dict[str, Any]]:
    explicit = _explicit_markers(reviews, events, human_artifacts)
    last_verdict = reviews[-1].get("verdict") if reviews else None
    decisions = [event.get("decision") for event in events if event.get("event") == "human_decision"]
    if not decisions:
        decisions = [item.get("decision") for item in human_artifacts]
    final_gate = [item for item in decisions if item in {"approve", "reject"}]

    if "false_pass" in explicit:
        false_pass = explicit["false_pass"]
    elif last_verdict == "pass" and final_gate:
        rejected = "reject" in final_gate
        false_pass = _marker(
            True,
            rejected,
            "verdict=pass 且最终验收 reject" if rejected else "verdict=pass 且最终验收 approve",
        )
    elif last_verdict == "pass":
        false_pass = _marker(False, None, "verdict=pass 但没有最终验收决策，误 pass 不可判定")
    else:
        false_pass = _marker(False, None, "没有 verdict=pass，无法按最终验收对照判定误 pass")

    escalated_resolve = _escalation_resolve_count(events) > 0 or (
        last_verdict == "fail" and "resolve" in decisions and "approve" not in decisions
    )
    false_reject = explicit.get("false_reject") or _marker(
        determinable=last_verdict == "fail" and escalated_resolve,
        value=True if last_verdict == "fail" and escalated_resolve else (False if last_verdict == "fail" else None),
        reason=(
            "verdict=fail 且升级裁决 resolve"
            if last_verdict == "fail" and escalated_resolve
            else (
                "verdict=fail 且未见升级 resolve"
                if last_verdict == "fail"
                else "没有以 fail 结束的审查，无法按升级裁决对照判定误拒"
            )
        ),
    )

    missed = explicit.get("missed_defect") or _marker(
        False,
        None,
        "现有审计与工件没有独立金标准，漏检不可判定",
    )
    return {
        "false_pass": false_pass,
        "false_reject": false_reject,
        "missed_defect": missed,
    }


def _explicit_markers(
    reviews: List[Dict[str, Any]],
    events: List[Dict[str, Any]],
    human_artifacts: List[Dict[str, Any]],
) -> Dict[str, Dict[str, Any]]:
    found: Dict[str, Dict[str, Any]] = {}
    blobs: List[Dict[str, Any]] = []
    blobs.extend(reviews)
    blobs.extend(events)
    blobs.extend(human_artifacts)
    mapping = {
        "false_pass": ("false_pass", "false_pass_marker"),
        "false_reject": ("false_reject", "false_reject_marker"),
        "missed_defect": ("missed_defect", "leak_marker", "false_negative"),
    }
    for blob in blobs:
        if not isinstance(blob, dict):
            continue
        for key, aliases in mapping.items():
            for alias in aliases:
                if alias in blob:
                    found[key] = _marker(True, bool(blob.get(alias)), f"explicit marker {alias}")
    return found


def _replay_snapshot(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    decisions = [item.get("decision") for item in events if item.get("event") == "human_decision"]
    transitions = [item for item in events if item.get("event") == "state_transition"]
    return {
        "event_count": len(events),
        "event_kinds": sorted({str(item.get("event")) for item in events if item.get("event")}),
        "human_decisions": decisions,
        "first_transition_from": transitions[0].get("from") if transitions else None,
        "last_transition_to": transitions[-1].get("to") if transitions else None,
    }


def _marker(determinable: bool, value: Optional[bool], reason: str) -> Dict[str, Any]:
    return {"determinable": determinable, "value": value, "reason": reason}


def _as_int(value: Any) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0
