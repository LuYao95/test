from __future__ import annotations

import json
import re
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
        if agent_role == "requirement_reviewer":
            self._validate_requirement_grading(payload)
        if agent_role == "test_case_writer":
            self._validate_case_consistency(payload)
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
        if verdict == "pass" and payload.get("defects"):
            raise SchemaValidationError(
                "test_case_reviewer",
                ["verdict=pass cannot include defects"],
            )

    @staticmethod
    def _validate_requirement_grading(payload: dict[str, Any]) -> None:
        issues = payload.get("issues") or []
        counts = {
            "blocker": sum(1 for item in issues if item.get("severity") == "blocker"),
            "major": sum(1 for item in issues if item.get("severity") == "major"),
            "minor": sum(1 for item in issues if item.get("severity") == "minor"),
        }
        errors = []
        if int(payload.get("blocking_count") or 0) != counts["blocker"]:
            errors.append("blocking_count must equal blocker issue count")
        if int(payload.get("major_count") or 0) != counts["major"]:
            errors.append("major_count must equal major issue count")
        if int(payload.get("minor_count") or 0) != counts["minor"]:
            errors.append("minor_count must equal minor issue count")
        if counts["blocker"] and payload.get("overall_status") != "blocked":
            errors.append("blocker issues require overall_status=blocked")
        if payload.get("overall_status") == "blocked" and counts["blocker"] == 0:
            errors.append("overall_status=blocked requires at least one blocker issue")
        if counts["major"]:
            questions = [str(item).strip() for item in (payload.get("clarification_questions") or []) if str(item).strip()]
            assumptions = [str(item).strip() for item in (payload.get("unverified_assumptions") or []) if str(item).strip()]
            if not questions and not assumptions:
                errors.append("major issues must be written to clarification_questions or unverified_assumptions")
            for item in issues:
                if item.get("severity") != "major":
                    continue
                if not str(item.get("suggested_clarification") or "").strip():
                    errors.append(f"{item.get('issue_id')}: major issue requires suggested_clarification")
                elif not _major_is_recorded(item, questions, assumptions):
                    errors.append(
                        f"{item.get('issue_id')}: major issue must be written to clarification_questions or unverified_assumptions"
                    )
        if errors:
            raise SchemaValidationError("requirement_reviewer", errors)

    def _validate_case_consistency(self, payload: dict[str, Any]) -> None:
        errors = find_case_consistency_errors(payload)
        if errors:
            raise SchemaValidationError("test_case_writer", errors)

    def validate_review_coverage(
        self,
        review: dict[str, Any],
        case_set: dict[str, Any],
        doc_text: str = "",
        clarification_notes: str = "",
    ) -> None:
        if review.get("verdict") != "pass":
            return
        required_ids = {
            str(item.get("requirement_id"))
            for item in (case_set.get("traceability_matrix") or [])
            if item.get("requirement_id")
        }
        covered_refs = [
            str(item.get("requirement_ref"))
            for item in (review.get("coverage_matrix") or [])
            if item.get("requirement_ref")
        ]
        missing = sorted(
            requirement_id
            for requirement_id in required_ids
            if not any(_covers_requirement(requirement_id, ref) for ref in covered_refs)
        )
        errors = []
        if missing:
            errors.append("verdict=pass coverage_matrix missing requirement_id: " + ", ".join(missing))
        errors.extend(find_case_consistency_errors(case_set))
        errors.extend(find_missing_core_paths(case_set, doc_text))
        errors.extend(find_missing_clarified_paths(case_set, clarification_notes))
        if errors:
            raise SchemaValidationError("test_case_reviewer", errors)


LENGTH_CLAIM_RE = re.compile(r"(?:长度|长度为|长为)\s*(\d+)|(\d+)\s*(?:位|个字符|字符)")
PASSWORD_TOKEN_RE = re.compile(r"[A-Za-z0-9!@#$%^&*._+\-?=]+")


def _covers_requirement(requirement_id: str, requirement_ref: str) -> bool:
    ref = (requirement_ref or "").strip()
    return (
        ref == requirement_id
        or ref.startswith(requirement_id + " ")
        or ref.startswith(requirement_id + ":")
        or ref.startswith(requirement_id + "：")
    )


def find_case_consistency_errors(case_set: dict[str, Any]) -> list[str]:
    errors = find_case_length_mismatches(case_set)
    for case in case_set.get("cases") or []:
        errors.extend(_case_numeric_and_state_errors(case))
    return errors


def find_missing_core_paths(case_set: dict[str, Any], doc_text: str) -> list[str]:
    if not (doc_text or "").strip():
        return []
    blob = _case_set_text(case_set)
    missing = []
    for name, doc_markers, case_markers in CORE_PATH_RULES:
        if name == "锁定" and "尚未写明" in doc_text:
            continue
        if any(marker in doc_text for marker in doc_markers) and not any(marker in blob for marker in case_markers):
            missing.append(name)
    if missing:
        return ["verdict=pass missing core path: " + ", ".join(missing)]
    return []


CLARIFIED_PATH_RULES = (
    ("会话过期", ("会话", "过期", "2 小时", "2小时", "登录态"), ("过期", "重定向")),
    ("锁定", ("锁定", "连续失败 5 次", "失败 5 次"), ("锁定",)),
    ("解锁", ("解锁", "15 分钟"), ("解锁", "到期")),
)


def find_missing_clarified_paths(case_set: dict[str, Any], clarification_notes: str) -> list[str]:
    notes = clarification_notes or ""
    if not notes.strip():
        return []
    if "按当前需求文档已写明规则执行" in notes:
        return ["verdict=pass clarification answer is incomplete"]
    blob = _case_set_text(case_set)
    missing = []
    for name, note_markers, case_markers in CLARIFIED_PATH_RULES:
        if any(marker in notes for marker in note_markers) and not any(marker in blob for marker in case_markers):
            missing.append(name)
    if missing:
        return ["verdict=pass missing clarified path: " + ", ".join(missing)]
    return []


def find_case_length_mismatches(case_set: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for case in case_set.get("cases") or []:
        case_id = str(case.get("case_id") or "unknown")
        fields = [str(case.get("title") or "")]
        for key in ("steps", "expected_results", "test_data", "preconditions"):
            fields.extend(str(item) for item in (case.get(key) or []))
        for field in fields:
            errors.extend(_length_mismatches_in_text(case_id, field))
    return errors


def _length_mismatches_in_text(case_id: str, text: str) -> list[str]:
    errors: list[str] = []
    for match in LENGTH_CLAIM_RE.finditer(text or ""):
        claimed = int(match.group(1) or match.group(2))
        token = _nearest_password_token(text, match.start(), match.end())
        if token and len(token) != claimed:
            errors.append(
                f"{case_id}: claimed length {claimed} does not match actual length {len(token)} for {token}"
            )
    return errors


CLOCK_TOKEN_RE = re.compile(r"^T\d+(?:\+\d+(?:min|h|s|d)?)?$", re.IGNORECASE)


def _is_password_token(token: str) -> bool:
    if "@" in token or "." in token or token.lower() in {"home", "login", "http", "https"}:
        return False
    if CLOCK_TOKEN_RE.fullmatch(token) or token.upper().startswith("T0+"):
        return False
    has_letter = any(char.isalpha() for char in token)
    has_digit_or_symbol = any(char.isdigit() or char in "!@#$%^&*._+\\-?=" for char in token)
    return has_letter and has_digit_or_symbol and len(token) >= 4


def _first_password_token(text: str) -> str:
    for token in PASSWORD_TOKEN_RE.findall(text or ""):
        if _is_password_token(token):
            return token
    return ""


def _nearest_password_token(text: str, start: int, end: int) -> str:
    before_token = ""
    before_distance = 10**9
    for match in PASSWORD_TOKEN_RE.finditer(text[:start]):
        token = match.group(0)
        distance = start - match.end()
        if _is_password_token(token) and distance <= 24 and distance <= before_distance:
            before_token = token
            before_distance = distance
    after_token = ""
    after_distance = 10**9
    for match in PASSWORD_TOKEN_RE.finditer(text[end:]):
        token = match.group(0)
        if _is_password_token(token):
            after_token = token
            after_distance = match.start()
            break
    if before_token and (not after_token or before_distance <= after_distance):
        return before_token
    return after_token


CORE_PATH_RULES = [
    ("成功登录", ("登录",), ("登录成功", "进入 /home", "跳转到 /home", "进入首页")),
    ("失败提示", ("失败", "密码错误"), ("邮箱或密码错误", "提示失败", "提示密码错误", "提示")),
    ("锁定", ("锁定",), ("锁定",)),
    ("解锁", ("解锁",), ("解锁", "锁定解除", "到期")),
    ("会话过期", ("过期", "2 小时"), ("过期",)),
]
FAIL_COUNT_RE = re.compile(r"(?:连续)?(?:失败|错误密码)[^\d]{0,8}(\d+)\s*次")
LOCK_MINUTES_RE = re.compile(r"锁定[^\d]{0,8}(\d+)\s*分钟")
TOKEN_RE = re.compile(r"[\u4e00-\u9fff]{2,}|[A-Za-z0-9_-]{3,}")
STOP_TOKENS = {"请明确", "什么", "是否", "如何", "以及", "或者", "一个", "没有"}


def _chinese_ngrams(text: str, size: int = 4) -> list[str]:
    grams: list[str] = []
    for chunk in re.findall(r"[\u4e00-\u9fff]+", text):
        if len(chunk) >= size:
            grams.extend(chunk[index : index + size] for index in range(len(chunk) - size + 1))
        elif len(chunk) >= 2 and chunk not in STOP_TOKENS:
            grams.append(chunk)
    return grams


def _major_is_recorded(issue: dict[str, Any], questions: list[str], assumptions: list[str]) -> bool:
    blob = " ".join(questions + assumptions)
    for text in (
        str(issue.get("suggested_clarification") or ""),
        str(issue.get("description") or ""),
        str(issue.get("issue_id") or ""),
    ):
        if text and text in blob:
            return True
        tokens = [token for token in TOKEN_RE.findall(text) if token not in STOP_TOKENS]
        if any(token in blob for token in tokens):
            return True
        if any(gram in blob for gram in _chinese_ngrams(text)):
            return True
    return False


def _has_unnegated(text: str, phrase: str) -> bool:
    start = 0
    while True:
        pos = text.find(phrase, start)
        if pos < 0:
            return False
        prefix = text[max(0, pos - 2) : pos]
        if not any(neg in prefix for neg in ("不", "未", "没", "无")):
            return True
        start = pos + len(phrase)


def _case_set_text(case_set: dict[str, Any]) -> str:
    parts: list[str] = []
    for case in case_set.get("cases") or []:
        parts.append(str(case.get("title") or ""))
        for key in ("steps", "expected_results", "preconditions", "test_data"):
            parts.extend(str(item) for item in (case.get(key) or []))
    return "\n".join(parts)


def _case_numeric_and_state_errors(case: dict[str, Any]) -> list[str]:
    case_id = str(case.get("case_id") or "unknown")
    steps = "\n".join(str(item) for item in (case.get("steps") or []))
    expected = "\n".join(str(item) for item in (case.get("expected_results") or []))
    errors: list[str] = []
    step_counts = set(FAIL_COUNT_RE.findall(steps))
    expected_counts = set(FAIL_COUNT_RE.findall(expected))
    if step_counts and expected_counts and step_counts.isdisjoint(expected_counts):
        errors.append(f"{case_id}: steps and expected_results use conflicting failure counts")
    step_locks = set(LOCK_MINUTES_RE.findall(steps + "\n" + "\n".join(str(item) for item in (case.get("preconditions") or []))))
    expected_locks = set(LOCK_MINUTES_RE.findall(expected))
    if step_locks and expected_locks and step_locks.isdisjoint(expected_locks):
        errors.append(f"{case_id}: steps and expected_results use conflicting lock durations")
    for item in case.get("expected_results") or []:
        text = str(item)
        success = (
            _has_unnegated(text, "登录成功")
            or _has_unnegated(text, "跳转到 /home")
            or _has_unnegated(text, "进入 /home")
            or _has_unnegated(text, "进入首页")
        )
        failed = (
            "不进入 /home" in text
            or "未进入 /home" in text
            or _has_unnegated(text, "重定向到 /login")
            or "登录失败" in text
        )
        if success and failed:
            errors.append(f"{case_id}: expected result mixes successful and failed login states")
    return errors
