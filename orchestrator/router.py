from __future__ import annotations

from typing import Any, Literal


def route_after_req_review(req_review: dict[str, Any]) -> Literal["human_clarify", "case_gen", "fail"]:
    status = req_review["overall_status"]
    if status == "blocked":
        return "human_clarify"
    if status in ("clear", "partial"):
        return "case_gen"
    return "fail"


def route_after_case_gen(case_set: dict[str, Any]) -> Literal["human_clarify", "case_review", "fail"]:
    status = case_set["generation_status"]
    if status == "blocked_by_requirement":
        return "human_clarify"
    if status in ("draft_ready", "partial"):
        return "case_review"
    return "fail"


def route_after_case_review(
    case_review: dict[str, Any],
    revision_attempt: int,
    max_revision_attempts: int,
) -> Literal["final_acceptance", "revise", "escalate"]:
    verdict = case_review["verdict"]
    if verdict == "pass":
        return "final_acceptance"
    if verdict == "fail":
        return "revise" if revision_attempt < max_revision_attempts else "escalate"
    return "escalate"
