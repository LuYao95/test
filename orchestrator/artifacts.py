from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from orchestrator.errors import ArtifactStoreConfigError, WorkflowExistsError
from orchestrator.paths import ARTIFACTS_DIR


class ArtifactStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or ARTIFACTS_DIR
        self.root.mkdir(parents=True, exist_ok=True)

    def workflow_dir(self, workflow_id: str) -> Path:
        path = self.root / workflow_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    def workflow_exists(self, workflow_id: str) -> bool:
        path = self.root / workflow_id
        return path.exists()

    def claim_workflow(self, workflow_id: str) -> Path:
        path = self.root / workflow_id
        try:
            path.mkdir(parents=False, exist_ok=False)
        except FileExistsError as exc:
            raise WorkflowExistsError(workflow_id) from exc
        return path

    def write_text(self, workflow_id: str, relative: str, content: str, version: str = "1") -> dict[str, str]:
        path = self.workflow_dir(workflow_id) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return {
            "type": Path(relative).parts[0],
            "ref": str(Path("artifacts") / workflow_id / relative).replace("\\", "/"),
            "version": version,
        }

    def write_json(self, workflow_id: str, relative: str, payload: Any, version: str = "1") -> dict[str, str]:
        return self.write_text(
            workflow_id,
            relative,
            json.dumps(payload, ensure_ascii=False, indent=2),
            version=version,
        )

    def read_text(self, ref: str) -> str:
        path = self._resolve(ref)
        return path.read_text(encoding="utf-8")

    def read_json(self, ref: str) -> Any:
        return json.loads(self.read_text(ref))

    def exists(self, ref: str) -> bool:
        return self._resolve(ref).exists()

    def _resolve(self, ref: str) -> Path:
        relative = ref.split("@", 1)[0]
        if relative.startswith("artifacts/"):
            relative = relative[len("artifacts/") :]
        path = (self.root / relative).resolve()
        if self.root.resolve() not in path.parents and path != self.root.resolve():
            raise ValueError(f"artifact ref escapes store: {ref}")
        return path


def create_artifact_store(root: Path | None = None) -> Any:
    backend = (os.environ.get("MAS_ARTIFACT_STORE") or "local").strip().lower() or "local"
    if root is not None or backend == "local":
        return ArtifactStore(root)
    if backend == "s3":
        from orchestrator.s3_artifacts import S3ArtifactStore

        return S3ArtifactStore()
    raise ArtifactStoreConfigError(f"unsupported MAS_ARTIFACT_STORE: {backend}")
