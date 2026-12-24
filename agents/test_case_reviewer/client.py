from __future__ import annotations

import json
from typing import Any, Dict

from llm.gateway import LLMGateway
from orchestrator.paths import AGENTS_DIR


def run(
    gateway: LLMGateway,
    workflow_id: str,
    doc_ref: str,
    doc_text: str,
    case_set_ref: str,
    case_set: Dict[str, Any],
    clarification_notes: str = "",
    clarification_ref: str = "",
    assumptions_ref: str = "",
) -> Dict[str, Any]:
    role_dir = AGENTS_DIR / "test_case_reviewer"
    prompt = (role_dir / "prompt.txt").read_text(encoding="utf-8")
    schema = json.loads((role_dir / "schema.json").read_text(encoding="utf-8"))
    return gateway.invoke(
        role="test_case_reviewer",
        prompt=prompt,
        input_artifacts={
            "doc_ref": doc_ref,
            "document": doc_text,
            "case_set_ref": case_set_ref,
            "case_set": case_set,
            "clarification_notes": clarification_notes,
            "clarification_ref": clarification_ref,
            "assumptions_ref": assumptions_ref,
        },
        output_schema=schema,
        workflow_id=workflow_id,
    )
