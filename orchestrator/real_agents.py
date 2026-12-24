from __future__ import annotations

from typing import Any, Dict, List, Optional

from agents.requirement_reviewer import client as requirement_reviewer_client
from agents.test_case_reviewer import client as test_case_reviewer_client
from agents.test_case_writer import client as test_case_writer_client
from llm.gateway import LLMGateway


class RealAgents:
    def __init__(self, gateway: LLMGateway) -> None:
        self.gateway = gateway
        self.doc_text = ""

    def bind_document(self, doc_text: str) -> None:
        self.doc_text = doc_text

    def requirement_reviewer(self, doc_ref: str, doc_text: str, workflow_id: str = "") -> Dict[str, Any]:
        self.doc_text = doc_text
        return requirement_reviewer_client.run(self.gateway, workflow_id, doc_ref, doc_text)

    def test_case_writer(
        self,
        doc_ref: str,
        case_set_ref: str,
        clarification_notes: str,
        assumptions: List[str],
        return_items: Optional[List[Dict[str, Any]]] = None,
        workflow_id: str = "",
        req_review: Optional[Dict[str, Any]] = None,
        clarification_resolved: bool = False,
    ) -> Dict[str, Any]:
        output = test_case_writer_client.run(
            self.gateway,
            workflow_id,
            doc_ref,
            self.doc_text,
            case_set_ref,
            clarification_notes,
            assumptions,
            req_review=req_review,
            return_items=return_items,
            clarification_resolved=clarification_resolved,
        )
        output["case_set_ref"] = case_set_ref
        output["doc_ref"] = doc_ref
        return output

    def test_case_reviewer(
        self,
        doc_ref: str,
        case_set_ref: str,
        case_set: Dict[str, Any],
        revision_attempt: int,
        workflow_id: str = "",
        clarification_notes: str = "",
        clarification_ref: str = "",
        assumptions_ref: str = "",
    ) -> Dict[str, Any]:
        output = test_case_reviewer_client.run(
            self.gateway,
            workflow_id,
            doc_ref,
            self.doc_text,
            case_set_ref,
            case_set,
            clarification_notes=clarification_notes,
            clarification_ref=clarification_ref,
            assumptions_ref=assumptions_ref,
        )
        output["doc_ref"] = doc_ref
        output["reviewed_case_set_ref"] = case_set_ref
        if not output.get("review_id"):
            output["review_id"] = f"crv-{revision_attempt + 1:03d}"
        return output
