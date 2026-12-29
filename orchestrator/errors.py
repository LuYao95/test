class ArtifactStoreError(RuntimeError):
    """Raised when the artifact store cannot complete a read or write."""


class ArtifactStoreConfigError(ArtifactStoreError):
    """Raised when S3 artifact store is enabled but required config is missing."""


class RuntimeStoreError(RuntimeError):
    """Raised when the idempotency/timeout store cannot complete an operation."""


class RuntimeStoreConfigError(RuntimeStoreError):
    """Raised when Redis runtime store is enabled but required config is missing."""


class WorkflowExistsError(ValueError):
    def __init__(self, workflow_id: str) -> None:
        self.workflow_id = workflow_id
        super().__init__(f"workflow_id already exists and cannot be reused: {workflow_id}")


class WorkflowParallelError(RuntimeError):
    """Raised when same-workflow parallel execution fails."""


class WorkflowParallelConfigError(ValueError):
    """Raised when MAS_WORKFLOW_PARALLEL is invalid."""


class AgentTimeout(TimeoutError):
    def __init__(self, role: str, timeout_seconds: float, attempts: int) -> None:
        self.role = role
        self.timeout_seconds = timeout_seconds
        self.attempts = attempts
        super().__init__(f"{role} timed out after {attempts} attempts ({timeout_seconds}s)")
