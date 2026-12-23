from __future__ import annotations

import json
from typing import Any, Dict

from llm.gateway import LLMGateway
from orchestrator.paths import AGENTS_DIR


def run(gateway: LLMGateway, workflow_id: str, doc_ref: str, doc_text: str) -> Dict[str, Any]:
    role_dir = AGENTS_DIR / "requirement_reviewer"
    prompt = (role_dir / "prompt.txt").read_text(encoding="utf-8")
    schema = json.loads((role_dir / "schema.json").read_text(encoding="utf-8"))
    return gateway.invoke(
        role="requirement_reviewer",
        prompt=prompt,
        input_artifacts={"doc_ref": doc_ref, "document": doc_text},
        output_schema=schema,
        workflow_id=workflow_id,
    )
