from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Protocol

import httpx

from llm.config import LLMConfig
from llm.errors import AgentOutputInvalid
from orchestrator.artifacts import ArtifactStore
from orchestrator.audit import AuditLog
from orchestrator.validator import SchemaValidationError, SchemaValidator

CORRECTION_HINT = "上次输出未通过 Schema 校验，请严格按 Schema 输出合法 JSON，不要输出 Markdown 或解释。"
SHORTEN_HINT = "上次输出的 JSON 不完整或被截断。请缩短输出：只保留核心验收路径用例，确保返回完整可解析的 JSON，不要输出 Markdown 或解释。"


class ChatClient(Protocol):
    def complete(
        self,
        *,
        model: str,
        messages: List[Dict[str, str]],
        schema: Dict[str, Any],
        timeout: int,
        temperature: float,
    ) -> str:
        ...


class FakeLLMClient:
    def __init__(self, responses: List[Any]) -> None:
        self.responses = list(responses)
        self.calls: List[Dict[str, Any]] = []

    def complete(
        self,
        *,
        model: str,
        messages: List[Dict[str, str]],
        schema: Dict[str, Any],
        timeout: int,
        temperature: float,
    ) -> str:
        self.calls.append(
            {
                "model": model,
                "messages": messages,
                "schema_title": schema.get("title"),
                "timeout": timeout,
                "temperature": temperature,
            }
        )
        if not self.responses:
            raise RuntimeError("FakeLLMClient has no more responses")
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        if isinstance(item, dict):
            return json.dumps(item, ensure_ascii=False)
        return str(item)


class OpenAICompatibleClient:
    def __init__(self, config: LLMConfig) -> None:
        self.config = config

    def complete(
        self,
        *,
        model: str,
        messages: List[Dict[str, str]],
        schema: Dict[str, Any],
        timeout: int,
        temperature: float,
    ) -> str:
        url = self._chat_url()
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 8192,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": schema.get("title") or "AgentOutput",
                    "strict": True,
                    "schema": _schema_for_provider(schema),
                },
            },
        }
        try:
            return self._post(url, headers, payload, timeout)
        except httpx.HTTPStatusError as exc:
            if exc.response is not None and exc.response.status_code in {400, 404, 422}:
                payload["response_format"] = {"type": "json_object"}
                return self._post(url, headers, payload, timeout)
            raise

    def _post(self, url: str, headers: Dict[str, str], payload: Dict[str, Any], timeout: int) -> str:
        with httpx.Client(timeout=timeout) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("LLM response missing message content") from exc

    def _chat_url(self) -> str:
        base = self.config.base_url.rstrip("/")
        if base.endswith("/chat/completions"):
            return base
        if base.endswith("/v1"):
            return base + "/chat/completions"
        return base + "/v1/chat/completions"


class LLMGateway:
    def __init__(
        self,
        client: ChatClient,
        config: LLMConfig,
        validator: SchemaValidator,
        artifacts: ArtifactStore,
        audit: AuditLog,
    ) -> None:
        self.client = client
        self.config = config
        self.validator = validator
        self.artifacts = artifacts
        self.audit = audit

    def invoke(
        self,
        role: str,
        prompt: str,
        input_artifacts: Dict[str, Any],
        output_schema: Dict[str, Any],
        workflow_id: str,
    ) -> Dict[str, Any]:
        model = self.config.model_for(role) if self.config.models.get(role) else "fake-model"
        messages = [
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": (
                    "请只输出符合给定 JSON Schema 的 JSON 对象。\n"
                    + json.dumps(
                        {"input_artifacts": input_artifacts, "output_schema": output_schema},
                        ensure_ascii=False,
                    )
                ),
            },
        ]
        prompt_hash = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        last_error = "unknown"
        max_attempts = self.config.max_retries + 1
        started = time.time()

        for attempt in range(max_attempts):
            raw_output = ""
            validation_result = "failed"
            try:
                raw_output = self.client.complete(
                    model=model,
                    messages=messages,
                    schema=output_schema,
                    timeout=self.config.timeout_seconds,
                    temperature=self.config.temperature,
                )
                parsed = _parse_json_content(raw_output)
                self.validator.validate_agent_output(role, parsed)
                validation_result = "passed"
                self._record_trace(
                    workflow_id=workflow_id,
                    role=role,
                    model=model,
                    prompt_hash=prompt_hash,
                    input_artifacts=input_artifacts,
                    raw_output=raw_output,
                    validation_result=validation_result,
                    retry_count=attempt,
                    latency_ms=int((time.time() - started) * 1000),
                )
                return parsed
            except (ValueError, SchemaValidationError, json.JSONDecodeError, httpx.HTTPError) as exc:
                last_error = str(exc)
                self._record_trace(
                    workflow_id=workflow_id,
                    role=role,
                    model=model,
                    prompt_hash=prompt_hash,
                    input_artifacts=input_artifacts,
                    raw_output=raw_output,
                    validation_result=validation_result,
                    retry_count=attempt,
                    latency_ms=int((time.time() - started) * 1000),
                    error=last_error,
                )
                if attempt + 1 >= max_attempts:
                    break
                messages.append({"role": "assistant", "content": raw_output or last_error})
                hint = SHORTEN_HINT if _looks_truncated(raw_output, last_error) else CORRECTION_HINT
                if last_error:
                    hint = hint + " 校验错误：" + last_error
                messages.append({"role": "user", "content": hint})

        raise AgentOutputInvalid(role, last_error, self.config.max_retries)

    def _record_trace(
        self,
        *,
        workflow_id: str,
        role: str,
        model: str,
        prompt_hash: str,
        input_artifacts: Dict[str, Any],
        raw_output: str,
        validation_result: str,
        retry_count: int,
        latency_ms: int,
        error: Optional[str] = None,
    ) -> None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        trace = {
            "workflow_id": workflow_id,
            "role": role,
            "model": model,
            "prompt_hash": prompt_hash,
            "input_artifact_refs": _artifact_refs(input_artifacts),
            "input_content_hashes": _content_hashes(input_artifacts),
            "validation_result": validation_result,
            "retry_count": retry_count,
            "latency_ms": latency_ms,
        }
        if error:
            trace["error"] = error
        if self.config.trace_raw_output:
            trace["raw_output"] = raw_output
        else:
            trace["raw_output_hash"] = hashlib.sha256((raw_output or "").encode("utf-8")).hexdigest()
        self.artifacts.write_json(
            workflow_id,
            f"llm_traces/{role}-{stamp}.json",
            trace,
            version="1",
        )
        self.audit.write(
            "llm_call",
            workflow_id=workflow_id,
            role=role,
            model=model,
            prompt_hash=prompt_hash,
            validation_result=validation_result,
            rejection_reason=error,
            retry_count=retry_count,
            latency_ms=latency_ms,
        )


def _schema_for_provider(schema: Dict[str, Any]) -> Dict[str, Any]:
    cleaned = dict(schema)
    cleaned.pop("$schema", None)
    return cleaned


def _looks_truncated(raw_output: str, error: str) -> bool:
    text = (raw_output or "").strip()
    lowered = (error or "").lower()
    if "unterminated" in lowered:
        return True
    if not text.startswith("{"):
        return False
    if not text.endswith("}"):
        return True
    return "expecting value" in lowered or "expecting property" in lowered


def _parse_json_content(raw_output: str) -> Dict[str, Any]:
    text = (raw_output or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    parsed = json.loads(text)
    if not isinstance(parsed, dict):
        raise ValueError("LLM output is not a JSON object")
    return parsed


def _content_hashes(input_artifacts: Dict[str, Any]) -> Dict[str, str]:
    hashes = {}
    for key, value in input_artifacts.items():
        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
        hashes[key] = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    return hashes


def _artifact_refs(input_artifacts: Dict[str, Any]) -> List[str]:
    refs = []
    for key, value in input_artifacts.items():
        if key.endswith("_ref") and isinstance(value, str) and value:
            refs.append(value)
    return refs
