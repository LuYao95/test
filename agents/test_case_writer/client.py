from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from llm.gateway import LLMGateway
from orchestrator.paths import AGENTS_DIR


def run(
    gateway: LLMGateway,
    workflow_id: str,
    doc_ref: str,
    doc_text: str,
    case_set_ref: str,
    clarification_notes: str,
    assumptions: List[str],
    req_review: Optional[Dict[str, Any]] = None,
    return_items: Optional[List[Dict[str, Any]]] = None,
    clarification_resolved: bool = False,
) -> Dict[str, Any]:
    role_dir = AGENTS_DIR / "test_case_writer"
    prompt = (role_dir / "prompt.txt").read_text(encoding="utf-8")
    schema = json.loads((role_dir / "schema.json").read_text(encoding="utf-8"))
    return gateway.invoke(
        role="test_case_writer",
        prompt=prompt,
        input_artifacts={
            "doc_ref": doc_ref,
            "document": doc_text,
            "case_set_ref": case_set_ref,
            "clarification_notes": clarification_notes,
            "assumptions": assumptions,
            "requirement_review": req_review or {},
            "return_items": return_items or [],
            "clarification_resolved": clarification_resolved,
            "instruction": (
                "阻塞问题已有澄清结论，请继续编写用例。"
                if clarification_resolved
                else "若仍有阻塞问题未澄清，返回 blocked_by_requirement。"
            ),
        },
        output_schema=schema,
        workflow_id=workflow_id,
    )
