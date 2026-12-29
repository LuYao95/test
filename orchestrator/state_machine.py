from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from orchestrator.messages import make_envelope
from orchestrator.router import (
    route_after_case_gen,
    route_after_case_review,
    route_after_req_review,
)
from llm.errors import AgentOutputInvalid
from orchestrator.errors import AgentTimeout
from orchestrator.human import ClarificationInvalid, validate_clarification_answers
from orchestrator.runtime import Runtime
from orchestrator.validator import SchemaValidationError
from orchestrator.workflow_parallel import run_independent_steps


class WorkflowState(TypedDict, total=False):
    workflow_id: str
    correlation_id: str
    doc_ref: str
    doc_version: str
    doc_text: str
    req_review: Optional[Dict[str, Any]]
    clarification: Optional[Dict[str, Any]]
    case_set: Optional[Dict[str, Any]]
    case_review: Optional[Dict[str, Any]]
    revision_attempt: int
    clarification_rounds: int
    state: str
    human_decision: Optional[Dict[str, Any]]
    escalation_reason: str
    agent_failed: bool
    final_artifact_refs: List[Dict[str, str]]


class Orchestrator:
    def __init__(self, runtime: Runtime) -> None:
        self.runtime = runtime
        self.graph = self._build_graph()

    def run(self, doc_path: str, workflow_id: str | None = None) -> WorkflowState:
        workflow_id = workflow_id or self.runtime.new_workflow_id()
        self.runtime.artifacts.claim_workflow(workflow_id)
        correlation_id = f"corr-{workflow_id}"
        doc_text = self._read_doc(doc_path)
        doc_ref_obj = self._write_text(
            workflow_id, "doc/v1/product_doc.md", doc_text, version="1"
        )
        ingested = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="doc.ingested",
            source="human",
            target="orchestrator",
            payload={"doc_ref": doc_ref_obj["ref"], "doc_version": "1"},
            artifact_refs=[doc_ref_obj],
        )
        self._accept(ingested)
        self._transition(workflow_id, correlation_id, "INIT", "DOC_INGESTED", "doc.ingested", ingested["message_id"])

        initial: WorkflowState = {
            "workflow_id": workflow_id,
            "correlation_id": correlation_id,
            "doc_ref": doc_ref_obj["ref"],
            "doc_version": "1",
            "doc_text": doc_text,
            "req_review": None,
            "clarification": None,
            "case_set": None,
            "case_review": None,
            "revision_attempt": 0,
            "clarification_rounds": 0,
            "state": "DOC_INGESTED",
            "human_decision": None,
            "escalation_reason": "",
            "agent_failed": False,
            "final_artifact_refs": [],
        }
        try:
            result = self.graph.invoke(initial, {"recursion_limit": 50})
        except Exception as exc:
            if self.runtime.workflow_parallel == "parallel":
                self.runtime.audit.write(
                    "same_workflow_parallel_failed",
                    workflow_id=workflow_id,
                    correlation_id=correlation_id,
                    reason=str(exc),
                )
            raise
        return result

    def _read_doc(self, doc_path: str) -> str:
        from pathlib import Path

        return Path(doc_path).read_text(encoding="utf-8")

    def _write_text(
        self,
        workflow_id: str,
        relative: str,
        content: str,
        version: str = "1",
    ) -> dict[str, str]:
        if self.runtime.workflow_parallel != "parallel":
            return self.runtime.artifacts.write_text(workflow_id, relative, content, version=version)
        results = run_independent_steps(
            workflow_id,
            [
                (
                    f"write:{relative}",
                    lambda: self.runtime.artifacts.write_text(
                        workflow_id, relative, content, version=version
                    ),
                ),
                (
                    f"heartbeat:{relative}",
                    lambda: self._heartbeat_if_running(workflow_id),
                ),
            ],
            mode="parallel",
            audit=self.runtime.audit,
        )
        return results[0]

    def _write_json(
        self,
        workflow_id: str,
        relative: str,
        payload: Any,
        version: str = "1",
    ) -> dict[str, str]:
        if self.runtime.workflow_parallel != "parallel":
            return self.runtime.artifacts.write_json(workflow_id, relative, payload, version=version)
        results = run_independent_steps(
            workflow_id,
            [
                (
                    f"write:{relative}",
                    lambda: self.runtime.artifacts.write_json(
                        workflow_id, relative, payload, version=version
                    ),
                ),
                (
                    f"heartbeat:{relative}",
                    lambda: self._heartbeat_if_running(workflow_id),
                ),
            ],
            mode="parallel",
            audit=self.runtime.audit,
        )
        return results[0]

    def _heartbeat_if_running(self, workflow_id: str) -> bool:
        self.runtime.timeout.heartbeat(workflow_id)
        return True

    def _accept(self, envelope: dict[str, Any]) -> bool:
        self.runtime.validator.validate_envelope(envelope)
        if self.runtime.idempotency.seen(envelope["workflow_id"], envelope["message_id"]):
            self.runtime.audit.write(
                "duplicate_ignored",
                workflow_id=envelope["workflow_id"],
                correlation_id=envelope["correlation_id"],
                message_id=envelope["message_id"],
            )
            return False
        self.runtime.idempotency.mark(envelope["workflow_id"], envelope["message_id"])
        self.runtime.bus.publish(envelope)
        self.runtime.audit.message(envelope)
        return True

    def _transition(
        self,
        workflow_id: str,
        correlation_id: str,
        from_state: str,
        to_state: str,
        reason: str,
        message_id: str | None = None,
    ) -> None:
        self.runtime.audit.transition(
            workflow_id, correlation_id, from_state, to_state, reason, message_id
        )

    def _build_graph(self):
        graph = StateGraph(WorkflowState)
        graph.add_node("run_req_review", self._req_review)
        graph.add_node("run_human_clarify", self._human_clarify)
        graph.add_node("run_case_gen", self._case_gen)
        graph.add_node("run_case_review", self._case_review)
        graph.add_node("run_revise", self._revise)
        graph.add_node("run_final_acceptance", self._final_acceptance)
        graph.add_node("run_escalate", self._escalate)
        graph.add_node("run_complete", self._complete)
        graph.add_node("run_fail", self._fail)

        graph.add_edge(START, "run_req_review")
        graph.add_conditional_edges(
            "run_req_review",
            self._after_req_review,
            {
                "human_clarify": "run_human_clarify",
                "case_gen": "run_case_gen",
                "fail": "run_fail",
                "escalate": "run_escalate",
            },
        )
        graph.add_conditional_edges(
            "run_human_clarify",
            self._after_human_clarify,
            {"case_gen": "run_case_gen", "escalate": "run_escalate"},
        )
        graph.add_conditional_edges(
            "run_case_gen",
            self._after_case_gen,
            {
                "human_clarify": "run_human_clarify",
                "case_review": "run_case_review",
                "fail": "run_fail",
                "escalate": "run_escalate",
            },
        )
        graph.add_conditional_edges(
            "run_case_review",
            self._after_case_review,
            {
                "final_acceptance": "run_final_acceptance",
                "revise": "run_revise",
                "escalate": "run_escalate",
            },
        )
        graph.add_edge("run_revise", "run_case_gen")
        graph.add_conditional_edges(
            "run_final_acceptance",
            self._after_human_gate,
            {
                "complete": "run_complete",
                "revise": "run_revise",
                "escalate": "run_escalate",
            },
        )
        graph.add_conditional_edges(
            "run_escalate",
            self._after_human_gate,
            {
                "complete": "run_complete",
                "revise": "run_revise",
                "escalate": "run_escalate",
            },
        )
        graph.add_edge("run_complete", END)
        graph.add_edge("run_fail", END)
        return graph.compile()

    def _after_req_review(self, state: WorkflowState) -> str:
        if state.get("agent_failed"):
            return "escalate"
        return route_after_req_review(state["req_review"] or {})

    def _after_human_clarify(self, state: WorkflowState) -> str:
        if state.get("agent_failed"):
            return "escalate"
        return "case_gen"

    def _after_case_gen(self, state: WorkflowState) -> str:
        if state.get("agent_failed"):
            return "escalate"
        route = route_after_case_gen(state["case_set"] or {})
        if route == "human_clarify":
            max_rounds = int(self.runtime.config.get("max_clarification_rounds", 2))
            if int(state.get("clarification_rounds") or 0) >= max_rounds:
                return "escalate"
        return route

    def _after_case_review(self, state: WorkflowState) -> str:
        if state.get("agent_failed"):
            return "escalate"
        max_attempts = int(self.runtime.config.get("max_revision_attempts", 3))
        return route_after_case_review(
            state["case_review"] or {},
            int(state.get("revision_attempt") or 0),
            max_attempts,
        )

    def _after_human_gate(self, state: WorkflowState) -> str:
        decision = (state.get("human_decision") or {}).get("decision")
        if decision in {"approve", "resolve"}:
            return "complete"
        if decision in {"reject", "revise"}:
            return "revise"
        return "escalate"

    def _req_review(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        requested = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="req_review.requested",
            source="orchestrator",
            target="requirement_reviewer",
            payload={"doc_ref": state["doc_ref"], "doc_version": state["doc_version"]},
        )
        self._accept(requested)
        self._transition(
            workflow_id, correlation_id, state.get("state", "DOC_INGESTED"), "REQ_REVIEW_RUNNING", "req_review.requested"
        )
        try:
            output = self._run_agent(
                "requirement_reviewer",
                workflow_id,
                correlation_id,
                "REQ_REVIEW_RUNNING",
                lambda: self.runtime.agents.requirement_reviewer(
                    state["doc_ref"], state["doc_text"], workflow_id=workflow_id
                ),
            )
            self._validate_agent("requirement_reviewer", output, workflow_id, correlation_id)
        except (AgentOutputInvalid, SchemaValidationError, AgentTimeout) as exc:
            return self._agent_failed(workflow_id, correlation_id, "requirement_reviewer", exc, "REQ_REVIEW_RUNNING")
        artifact = self._write_json(
            workflow_id, "req_review/rr-001.json", output, version="1"
        )
        completed = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="req_review.completed",
            source="requirement_reviewer",
            target="orchestrator",
            payload={
                "review_id": output["review_id"],
                "overall_status": output["overall_status"],
                "blocking_count": output["blocking_count"],
                "artifact_ref": artifact["ref"],
            },
            artifact_refs=[artifact],
            requires_human=output["overall_status"] == "blocked",
        )
        self._accept(completed)
        return {"req_review": output, "state": "REQ_REVIEW_RUNNING"}

    def _human_clarify(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        req_review = state["req_review"] or {}
        blocking_ids = [
            issue["issue_id"] for issue in req_review.get("issues", []) if issue.get("severity") == "blocker"
        ]
        requested = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="clarification.requested",
            source="orchestrator",
            target="human",
            payload={
                "review_id": req_review.get("review_id", "rr-001"),
                "blocking_issue_ids": blocking_ids,
                "questions": req_review.get("clarification_questions", []),
                "artifact_ref": f"artifacts/{workflow_id}/req_review/rr-001.json",
            },
            requires_human=True,
        )
        self._accept(requested)
        self._transition(
            workflow_id,
            correlation_id,
            state.get("state", "REQ_REVIEW_RUNNING"),
            "WAITING_CLARIFICATION",
            "overall_status=blocked",
            requested["message_id"],
        )
        if self.runtime.human is None:
            raise RuntimeError("human gateway is required for clarification")
        questions = req_review.get("clarification_questions", [])
        issues = req_review.get("issues", [])
        result = self.runtime.human.clarify(workflow_id, questions, issues)
        decision = result["decision"]
        self.runtime.validator.validate("human_decision", decision)
        try:
            validate_clarification_answers(questions, result.get("answers", []), issues)
        except ClarificationInvalid as exc:
            self.runtime.audit.write(
                "clarification_rejected",
                workflow_id=workflow_id,
                correlation_id=correlation_id,
                reason=str(exc),
            )
            return {
                "agent_failed": True,
                "escalation_reason": f"clarification invalid: {exc}",
                "state": "WAITING_CLARIFICATION",
            }
        artifact = self._write_json(
            workflow_id,
            "clarification/cr-001.json",
            {"decision": decision, "answers": result.get("answers", [])},
            version="1",
        )
        provided = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="clarification.provided",
            source="human",
            target="orchestrator",
            payload={
                "review_id": req_review.get("review_id", "rr-001"),
                "resolved_issue_ids": blocking_ids,
                "answers_artifact_ref": artifact["ref"],
            },
            artifact_refs=[artifact],
        )
        self._accept(provided)
        self.runtime.audit.human_decision(workflow_id, correlation_id, decision, provided["message_id"])
        rounds = int(state.get("clarification_rounds") or 0) + 1
        return {
            "clarification": {"decision": decision, "answers": result.get("answers", []), "ref": artifact},
            "human_decision": decision,
            "clarification_rounds": rounds,
            "state": "WAITING_CLARIFICATION",
        }

    def _case_gen(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        attempt = int(state.get("revision_attempt") or 0)
        version = str(attempt + 1)
        case_set_ref = f"artifacts/{workflow_id}/case_set/cs-001-v{version}.json"
        clarification = state.get("clarification") or {}
        clarification_ref = (clarification.get("ref") or {}).get("ref", "")
        notes = "\n".join(clarification.get("answers") or [])
        assumptions = list((state.get("req_review") or {}).get("unverified_assumptions") or [])
        return_items = (state.get("case_review") or {}).get("return_items") or []

        requested = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="case_gen.requested" if attempt == 0 else "revision.requested",
            source="orchestrator",
            target="test_case_writer",
            payload=(
                {
                    "doc_ref": state["doc_ref"],
                    "review_id": (state.get("req_review") or {}).get("review_id", "rr-001"),
                    "clarification_ref": clarification_ref,
                    "assumptions_ref": f"artifacts/{workflow_id}/req_review/rr-001.json",
                }
                if attempt == 0
                else {
                    "case_set_ref": (state.get("case_set") or {}).get("case_set_ref", case_set_ref),
                    "return_items_ref": f"artifacts/{workflow_id}/case_review/crv-{attempt:03d}.json",
                    "attempt": attempt,
                }
            ),
            attempt=attempt,
        )
        self._accept(requested)
        self._transition(
            workflow_id,
            correlation_id,
            state.get("state", "WAITING_CLARIFICATION"),
            "CASE_GEN_RUNNING",
            requested["event_type"],
            requested["message_id"],
        )
        try:
            output = self._run_agent(
                "test_case_writer",
                workflow_id,
                correlation_id,
                "CASE_GEN_RUNNING",
                lambda: self.runtime.agents.test_case_writer(
                    state["doc_ref"],
                    case_set_ref,
                    notes,
                    assumptions,
                    return_items=return_items if attempt else None,
                    workflow_id=workflow_id,
                    req_review=state.get("req_review"),
                    clarification_resolved=bool(notes.strip()),
                ),
            )
            self._validate_agent("test_case_writer", output, workflow_id, correlation_id)
        except (AgentOutputInvalid, SchemaValidationError, AgentTimeout) as exc:
            return self._agent_failed(workflow_id, correlation_id, "test_case_writer", exc, "CASE_GEN_RUNNING")
        artifact = self._write_json(
            workflow_id, f"case_set/cs-001-v{version}.json", output, version=version
        )
        completed = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="case_gen.completed",
            source="test_case_writer",
            target="orchestrator",
            payload={
                "case_set_ref": output["case_set_ref"],
                "generation_status": output["generation_status"],
                "artifact_ref": artifact["ref"],
            },
            artifact_refs=[artifact],
            attempt=attempt,
        )
        self._accept(completed)
        updates = {"case_set": output, "state": "CASE_GEN_RUNNING"}
        max_rounds = int(self.runtime.config.get("max_clarification_rounds", 2))
        if (
            output.get("generation_status") == "blocked_by_requirement"
            and int(state.get("clarification_rounds") or 0) >= max_rounds
        ):
            updates["escalation_reason"] = "clarification rounds exceeded"
        return updates

    def _case_review(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        attempt = int(state.get("revision_attempt") or 0)
        case_set = state["case_set"] or {}
        requested = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="case_review.requested",
            source="orchestrator",
            target="test_case_reviewer",
            payload={
                "review_id": f"crv-{attempt + 1:03d}",
                "doc_ref": state["doc_ref"],
                "case_set_ref": case_set.get("case_set_ref", ""),
                "clarification_ref": ((state.get("clarification") or {}).get("ref") or {}).get("ref", ""),
                "assumptions_ref": f"artifacts/{workflow_id}/req_review/rr-001.json",
            },
            attempt=attempt,
        )
        self._accept(requested)
        self._transition(
            workflow_id,
            correlation_id,
            "CASE_GEN_RUNNING",
            "CASE_REVIEW_RUNNING",
            "case_review.requested",
            requested["message_id"],
        )
        try:
            output = self._run_agent(
                "test_case_reviewer",
                workflow_id,
                correlation_id,
                "CASE_REVIEW_RUNNING",
                lambda: self.runtime.agents.test_case_reviewer(
                    state["doc_ref"],
                    case_set.get("case_set_ref", ""),
                    case_set,
                    attempt,
                    workflow_id=workflow_id,
                    clarification_notes="\n".join((state.get("clarification") or {}).get("answers") or []),
                    clarification_ref=((state.get("clarification") or {}).get("ref") or {}).get("ref", ""),
                    assumptions_ref=f"artifacts/{workflow_id}/req_review/rr-001.json",
                ),
            )
            self._validate_agent("test_case_reviewer", output, workflow_id, correlation_id)
            self.runtime.validator.validate_review_coverage(
                output,
                case_set,
                state.get("doc_text") or "",
                clarification_notes="\n".join((state.get("clarification") or {}).get("answers") or []),
            )
        except (AgentOutputInvalid, SchemaValidationError, AgentTimeout) as exc:
            self.runtime.audit.write(
                "reasoning_rejected",
                workflow_id=workflow_id,
                correlation_id=correlation_id,
                agent_role="test_case_reviewer",
                validation_result="rejected",
                rejection_reason=str(exc),
            )
            return self._agent_failed(workflow_id, correlation_id, "test_case_reviewer", exc, "CASE_REVIEW_RUNNING")
        artifact = self._write_json(
            workflow_id, f"case_review/{output['review_id']}.json", output, version=str(attempt + 1)
        )
        completed = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="case_review.completed",
            source="test_case_reviewer",
            target="orchestrator",
            payload={
                "review_id": output["review_id"],
                "verdict": output["verdict"],
                "return_count": len(output.get("return_items") or []),
                "artifact_ref": artifact["ref"],
            },
            artifact_refs=[artifact],
            attempt=attempt,
            requires_human=output["verdict"] == "needs_human",
        )
        self._accept(completed)
        next_attempt = attempt + 1 if output["verdict"] == "fail" else attempt
        updates: dict[str, Any] = {
            "case_review": output,
            "revision_attempt": next_attempt,
            "state": "CASE_REVIEW_RUNNING",
        }
        if output["verdict"] == "fail" and next_attempt >= int(self.runtime.config.get("max_revision_attempts", 3)):
            updates["escalation_reason"] = "revision attempts exceeded"
        elif output["verdict"] == "needs_human":
            updates["escalation_reason"] = output.get("human_escalation_reason") or "reviewer requested human"
        return updates

    def _revise(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        self._transition(
            workflow_id,
            correlation_id,
            state.get("state", "CASE_REVIEW_RUNNING"),
            "REVISION_REQUIRED",
            "verdict=fail or human revise",
        )
        return {"state": "REVISION_REQUIRED"}

    def _final_acceptance(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        self._transition(
            workflow_id,
            correlation_id,
            "CASE_REVIEW_RUNNING",
            "AWAITING_FINAL_ACCEPTANCE",
            "verdict=pass",
        )
        if self.runtime.human is None:
            raise RuntimeError("human gateway is required for final acceptance")
        result = self.runtime.human.accept(workflow_id, state.get("case_review") or {})
        decision = result["decision"]
        self.runtime.validator.validate("human_decision", decision)
        artifact = self._write_json(
            workflow_id, f"human_decision/{decision['decision_id']}.json", decision, version="1"
        )
        provided = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="human_decision.provided",
            source="human",
            target="orchestrator",
            payload={"decision": decision["decision"], "notes": decision["notes"]},
            artifact_refs=[artifact],
        )
        self._accept(provided)
        self.runtime.audit.human_decision(workflow_id, correlation_id, decision, provided["message_id"])
        return {"human_decision": decision, "state": "AWAITING_FINAL_ACCEPTANCE"}

    def _escalate(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        reason = state.get("escalation_reason") or "automatic flow cannot decide"
        refs = []
        if state.get("case_review"):
            refs.append(
                {
                    "type": "case_review",
                    "ref": f"artifacts/{workflow_id}/case_review/{state['case_review']['review_id']}.json",
                    "version": str(state.get("revision_attempt") or 1),
                }
            )
        requested = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="human_escalation.requested",
            source="orchestrator",
            target="human",
            payload={"source_agent": "orchestrator", "reason": reason, "artifact_refs": refs},
            artifact_refs=refs,
            requires_human=True,
        )
        self._accept(requested)
        self._transition(
            workflow_id, correlation_id, state.get("state", "CASE_REVIEW_RUNNING"), "ESCALATED", reason
        )
        if self.runtime.human is None:
            raise RuntimeError("human gateway is required for escalation")
        result = self.runtime.human.escalate(workflow_id, reason, refs)
        decision = result["decision"]
        self.runtime.validator.validate("human_decision", decision)
        artifact = self._write_json(
            workflow_id, f"human_decision/{decision['decision_id']}.json", decision, version="1"
        )
        provided = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="human_decision.provided",
            source="human",
            target="orchestrator",
            payload={"decision": decision["decision"], "notes": decision["notes"]},
            artifact_refs=[artifact],
        )
        self._accept(provided)
        self.runtime.audit.human_decision(workflow_id, correlation_id, decision, provided["message_id"])
        return {"human_decision": decision, "state": "ESCALATED"}

    def _complete(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        report = {
            "workflow_id": workflow_id,
            "state": "COMPLETED",
            "req_review_status": (state.get("req_review") or {}).get("overall_status"),
            "generation_status": (state.get("case_set") or {}).get("generation_status"),
            "verdict": (state.get("case_review") or {}).get("verdict"),
            "human_decision": (state.get("human_decision") or {}).get("decision"),
            "revision_attempt": state.get("revision_attempt", 0),
        }
        artifact = self._write_json(workflow_id, "final_report.json", report, version="1")
        completed = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="workflow.completed",
            source="orchestrator",
            target="human",
            payload={"final_artifact_refs": [artifact]},
            artifact_refs=[artifact],
        )
        self._accept(completed)
        self._transition(
            workflow_id,
            correlation_id,
            state.get("state", "AWAITING_FINAL_ACCEPTANCE"),
            "COMPLETED",
            "human approve/resolve",
            completed["message_id"],
        )
        return {"state": "COMPLETED", "final_artifact_refs": [artifact]}

    def _fail(self, state: WorkflowState) -> dict[str, Any]:
        workflow_id = state["workflow_id"]
        correlation_id = state["correlation_id"]
        failed = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="workflow.failed",
            source="orchestrator",
            target="human",
            payload={"reason": "invalid decision field"},
        )
        self._accept(failed)
        self._transition(workflow_id, correlation_id, state.get("state", "INIT"), "FAILED", "invalid decision field")
        return {"state": "FAILED"}

    def tick_timeouts(self) -> list[dict[str, Any]]:
        expired = self.runtime.timeout.tick()
        for item in expired:
            self.runtime.audit.write(
                "state_timeout",
                workflow_id=item["workflow_id"],
                state=item["state"],
                elapsed_seconds=item["elapsed_seconds"],
            )
        return expired

    def _run_agent(
        self,
        role: str,
        workflow_id: str,
        correlation_id: str,
        state_name: str,
        fn,
    ) -> dict[str, Any]:
        self.tick_timeouts()
        self.runtime.timeout.enter(workflow_id, state_name)
        self.runtime.timeout.heartbeat(workflow_id)
        retries = int(self.runtime.config.get("timeout_retries", 1))
        try:
            return self.runtime.timeout.call(role, fn, retries=retries)
        except AgentTimeout as exc:
            self.runtime.audit.write(
                "agent_timeout",
                workflow_id=workflow_id,
                correlation_id=correlation_id,
                agent_role=role,
                state=state_name,
                timeout_seconds=exc.timeout_seconds,
                retry_count=max(exc.attempts - 1, 0),
                attempts=exc.attempts,
            )
            raise
        finally:
            self.runtime.timeout.leave(workflow_id)

    def _agent_failed(
        self,
        workflow_id: str,
        correlation_id: str,
        agent_role: str,
        exc: Exception,
        current_state: str,
    ) -> dict[str, Any]:
        reason = f"{agent_role} output invalid: {exc}"
        self.runtime.audit.write(
            "agent_output_invalid",
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            agent_role=agent_role,
            reason=reason,
        )
        failed = make_envelope(
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            event_type="human_escalation.requested",
            source="orchestrator",
            target="human",
            payload={"source_agent": agent_role, "reason": reason, "artifact_refs": []},
            requires_human=True,
        )
        self._accept(failed)
        return {
            "agent_failed": True,
            "escalation_reason": reason,
            "state": current_state,
        }

    def _validate_agent(
        self,
        agent_role: str,
        output: dict[str, Any],
        workflow_id: str,
        correlation_id: str,
    ) -> None:
        try:
            self.runtime.validator.validate_agent_output(agent_role, output)
        except SchemaValidationError as exc:
            self.runtime.audit.write(
                "schema_validation_failed",
                workflow_id=workflow_id,
                correlation_id=correlation_id,
                agent_role=agent_role,
                errors=exc.errors,
            )
            raise
