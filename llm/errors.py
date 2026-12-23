class LLMConfigError(ValueError):
    """真实 LLM 模式缺少必要配置。"""


class AgentOutputInvalid(ValueError):
    """Agent 连续输出非法 JSON 或未通过 Schema 校验。"""

    def __init__(self, role: str, reason: str, retry_count: int) -> None:
        self.role = role
        self.reason = reason
        self.retry_count = retry_count
        super().__init__(f"{role} output invalid after {retry_count} retries: {reason}")
