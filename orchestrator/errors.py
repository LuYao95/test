class WorkflowExistsError(ValueError):
    def __init__(self, workflow_id: str) -> None:
        self.workflow_id = workflow_id
        super().__init__(f"workflow_id already exists and cannot be reused: {workflow_id}")


class AgentTimeout(TimeoutError):
    def __init__(self, role: str, timeout_seconds: float, attempts: int) -> None:
        self.role = role
        self.timeout_seconds = timeout_seconds
        self.attempts = attempts
        super().__init__(f"{role} timed out after {attempts} attempts ({timeout_seconds}s)")
