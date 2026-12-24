from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker

from orchestrator.paths import AGENTS_DIR, CONFIG_DIR, SCHEMAS_DIR


class SchemaValidationError(ValueError):
    def __init__(self, schema_name: str, errors: list[str]) -> None:
        self.schema_name = schema_name
        self.errors = errors
        super().__init__(f"{schema_name} validation failed: {'; '.join(errors)}")


class SchemaValidator:
    def __init__(self) -> None:
        self._validators = {
            "envelope": self._load(SCHEMAS_DIR / "envelope.schema.json"),
            "human_decision": self._load(SCHEMAS_DIR / "human_decision.schema.json"),
            "artifact_ref": self._load(SCHEMAS_DIR / "artifact_ref.schema.json"),
            "requirement_reviewer": self._load(AGENTS_DIR / "requirement_reviewer" / "schema.json"),
            "test_case_writer": self._load(AGENTS_DIR / "test_case_writer" / "schema.json"),
            "test_case_reviewer": self._load(AGENTS_DIR / "test_case_reviewer" / "schema.json"),
        }
        contracts_path = CONFIG_DIR / "payload_contracts.yaml"
        with contracts_path.open(encoding="utf-8") as handle:
            self._payload_contracts = yaml.safe_load(handle) or {}

    @staticmethod
    def _load(path: Path) -> Draft202012Validator:
        with path.open(encoding="utf-8") as handle:
            schema = json.load(handle)
        return Draft202012Validator(schema, format_checker=FormatChecker())

    def validate(self, schema_name: str, payload: Any) -> None:
        validator = self._validators[schema_name]
        errors = [
            f"{'/'.join(str(part) for part in error.path) or '<root>'}: {error.message}"
            for error in sorted(validator.iter_errors(payload), key=lambda item: list(item.path))
        ]
        if errors:
            raise SchemaValidationError(schema_name, errors)

    def validate_envelope(self, envelope: dict[str, Any]) -> None:
        self.validate("envelope", envelope)
        for ref in envelope.get("artifact_refs", []):
            self.validate("artifact_ref", ref)
        self.validate_payload(envelope["event_type"], envelope["payload"])

    def validate_payload(self, event_type: str, payload: dict[str, Any]) -> None:
        required = self._payload_contracts.get(event_type)
        if required is None:
            raise SchemaValidationError("payload", [f"unknown event_type: {event_type}"])
        missing = [field for field in required if field not in payload]
        if missing:
            raise SchemaValidationError(
                "payload",
                [f"{event_type} missing fields: {', '.join(missing)}"],
            )

    def validate_agent_output(self, agent_role: str, payload: dict[str, Any]) -> None:
        self.validate(agent_role, payload)
        if agent_role == "test_case_reviewer":
            self._validate_review_reasoning(payload)

    @staticmethod
    def _validate_review_reasoning(payload: dict[str, Any]) -> None:
        verdict = payload.get("verdict")
        if verdict == "pass" and not payload.get("coverage_matrix"):
            raise SchemaValidationError(
                "test_case_reviewer",
                ["verdict=pass requires a non-empty coverage_matrix"],
            )
        if verdict == "fail" and not payload.get("return_items"):
            raise SchemaValidationError(
                "test_case_reviewer",
                ["verdict=fail requires a non-empty return_items"],
            )
        if verdict == "fail":
            for index, item in enumerate(payload.get("return_items") or []):
                if not str(item.get("reason") or "").strip() or not str(item.get("suggested_fix") or "").strip():
                    raise SchemaValidationError(
                        "test_case_reviewer",
                        [f"return_items[{index}] requires non-empty reason and suggested_fix"],
                    )

    def validate_review_coverage(self, review: dict[str, Any], case_set: dict[str, Any]) -> None:
        if review.get("verdict") != "pass":
            return
        required_ids = {
            str(item.get("requirement_id"))
            for item in (case_set.get("traceability_matrix") or [])
            if item.get("requirement_id")
        }
        covered_ids = {
            str(item.get("requirement_ref"))
            for item in (review.get("coverage_matrix") or [])
            if item.get("requirement_ref")
        }
        missing = sorted(required_ids - covered_ids)
        if missing:
            raise SchemaValidationError(
                "test_case_reviewer",
                ["verdict=pass coverage_matrix missing requirement_id: " + ", ".join(missing)],
            )
