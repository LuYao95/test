from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

from llm.errors import LLMConfigError
from orchestrator.paths import ROOT

ROLE_MODEL_ENV = {
    "requirement_reviewer": "MAS_LLM_MODEL_REQUIREMENT_REVIEWER",
    "test_case_writer": "MAS_LLM_MODEL_TEST_CASE_WRITER",
    "test_case_reviewer": "MAS_LLM_MODEL_TEST_CASE_REVIEWER",
}

REQUIRED_ENV = [
    "MAS_LLM_BASE_URL",
    "MAS_LLM_API_KEY",
    "MAS_LLM_MODEL_REQUIREMENT_REVIEWER",
    "MAS_LLM_MODEL_TEST_CASE_WRITER",
    "MAS_LLM_MODEL_TEST_CASE_REVIEWER",
]


def load_dotenv(path: Path | None = None) -> None:
    env_path = path or (ROOT / ".env")
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name = name.strip()
        value = value.strip().strip('"').strip("'")
        if name and name not in os.environ:
            os.environ[name] = value


def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def _env_bool(name: str, default: bool) -> bool:
    raw = _env(name)
    if not raw:
        return default
    return raw.lower() in {"1", "true", "yes", "on"}


@dataclass
class LLMConfig:
    provider: str
    base_url: str
    api_key: str
    models: Dict[str, str]
    timeout_seconds: int
    max_retries: int
    temperature: float
    trace_raw_output: bool

    def require(self) -> None:
        missing = [name for name in REQUIRED_ENV if not _env(name)]
        if missing:
            raise LLMConfigError(
                "真实 LLM 模式缺少环境变量: "
                + ", ".join(missing)
                + "。请配置后重试，系统不会回退到 Mock。"
            )
        if not self.base_url or not self.api_key:
            raise LLMConfigError("真实 LLM 模式缺少 MAS_LLM_BASE_URL 或 MAS_LLM_API_KEY。")
        for role, env_name in ROLE_MODEL_ENV.items():
            if not self.models.get(role):
                raise LLMConfigError(f"真实 LLM 模式缺少环境变量: {env_name}")

    def model_for(self, role: str) -> str:
        model = self.models.get(role) or ""
        if not model:
            raise LLMConfigError(f"未配置角色 {role} 的模型名")
        return model


def load_llm_config() -> LLMConfig:
    load_dotenv()
    return LLMConfig(
        provider=_env("MAS_LLM_PROVIDER", "openai_compatible"),
        base_url=_env("MAS_LLM_BASE_URL"),
        api_key=_env("MAS_LLM_API_KEY"),
        models={role: _env(env_name) for role, env_name in ROLE_MODEL_ENV.items()},
        timeout_seconds=int(_env("MAS_LLM_TIMEOUT_SECONDS", "600") or "600"),
        max_retries=int(_env("MAS_LLM_MAX_RETRIES", "1") or "1"),
        temperature=float(_env("MAS_LLM_TEMPERATURE", "0") or "0"),
        trace_raw_output=_env_bool("MAS_LLM_TRACE_RAW_OUTPUT", True),
    )
