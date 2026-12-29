from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Protocol

from orchestrator.errors import ArtifactStoreConfigError, ArtifactStoreError, WorkflowExistsError


class S3Client(Protocol):
    def put_bytes(self, key: str, payload: bytes) -> None:
        ...

    def get_bytes(self, key: str) -> bytes:
        ...

    def exists(self, key: str) -> bool:
        ...


class FakeS3Client:
    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail
        self.objects: dict[str, bytes] = {}

    def put_bytes(self, key: str, payload: bytes) -> None:
        self._raise_if_failed()
        self.objects[key] = payload

    def get_bytes(self, key: str) -> bytes:
        self._raise_if_failed()
        if key not in self.objects:
            raise ArtifactStoreError(f"s3 object not found: {key}")
        return self.objects[key]

    def exists(self, key: str) -> bool:
        self._raise_if_failed()
        return key in self.objects

    def _raise_if_failed(self) -> None:
        if self.fail:
            raise ArtifactStoreError("s3 backend unavailable")


class BotoS3Client:
    def __init__(
        self,
        *,
        bucket: str,
        region: str | None = None,
        endpoint_url: str | None = None,
    ) -> None:
        try:
            import boto3
            from botocore.exceptions import BotoCoreError, ClientError
        except ImportError as exc:
            raise ArtifactStoreConfigError("boto3 is required when MAS_ARTIFACT_STORE=s3") from exc
        self.bucket = bucket
        self._client_error = ClientError
        self._botocore_error = BotoCoreError
        self._client = boto3.client("s3", region_name=region, endpoint_url=endpoint_url)

    def put_bytes(self, key: str, payload: bytes) -> None:
        try:
            self._client.put_object(Bucket=self.bucket, Key=key, Body=payload)
        except (self._client_error, self._botocore_error) as exc:
            raise ArtifactStoreError("s3 write failed") from exc

    def get_bytes(self, key: str) -> bytes:
        try:
            response = self._client.get_object(Bucket=self.bucket, Key=key)
            return response["Body"].read()
        except (self._client_error, self._botocore_error) as exc:
            raise ArtifactStoreError("s3 read failed") from exc

    def exists(self, key: str) -> bool:
        try:
            self._client.head_object(Bucket=self.bucket, Key=key)
            return True
        except self._client_error as exc:
            code = str(exc.response.get("Error", {}).get("Code", ""))
            if code in {"404", "NoSuchKey", "NotFound"}:
                return False
            raise ArtifactStoreError("s3 exists check failed") from exc
        except self._botocore_error as exc:
            raise ArtifactStoreError("s3 exists check failed") from exc


def load_s3_settings() -> dict[str, str]:
    bucket = (os.environ.get("MAS_S3_BUCKET") or "").strip()
    if not bucket:
        raise ArtifactStoreConfigError("MAS_S3_BUCKET is required when MAS_ARTIFACT_STORE=s3")
    return {
        "bucket": bucket,
        "prefix": (os.environ.get("MAS_S3_PREFIX") or "artifacts").strip().strip("/"),
        "region": (os.environ.get("MAS_S3_REGION") or "").strip(),
        "endpoint_url": (os.environ.get("MAS_S3_ENDPOINT") or "").strip(),
    }


class S3ArtifactStore:
    def __init__(self, client: S3Client | None = None, prefix: str | None = None) -> None:
        settings = None
        if client is None:
            settings = load_s3_settings()
            client = BotoS3Client(
                bucket=settings["bucket"],
                region=settings["region"] or None,
                endpoint_url=settings["endpoint_url"] or None,
            )
            prefix = prefix or settings["prefix"]
        self.client = client
        self.prefix = (prefix or "artifacts").strip().strip("/")
        self.root = Path("artifacts")

    def workflow_dir(self, workflow_id: str) -> Path:
        return Path("artifacts") / workflow_id

    def workflow_exists(self, workflow_id: str) -> bool:
        return self.client.exists(self._claim_key(workflow_id))

    def claim_workflow(self, workflow_id: str) -> Path:
        if self.workflow_exists(workflow_id):
            raise WorkflowExistsError(workflow_id)
        self.client.put_bytes(self._claim_key(workflow_id), b"claimed")
        return self.workflow_dir(workflow_id)

    def write_text(self, workflow_id: str, relative: str, content: str, version: str = "1") -> dict[str, str]:
        self._validate_relative(relative)
        self.client.put_bytes(self._object_key(workflow_id, relative), content.encode("utf-8"))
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
        workflow_id, relative = self._split_ref(ref)
        return self.client.get_bytes(self._object_key(workflow_id, relative)).decode("utf-8")

    def read_json(self, ref: str) -> Any:
        return json.loads(self.read_text(ref))

    def exists(self, ref: str) -> bool:
        workflow_id, relative = self._split_ref(ref)
        return self.client.exists(self._object_key(workflow_id, relative))

    def _claim_key(self, workflow_id: str) -> str:
        return f"{self.prefix}/{workflow_id}/.claimed"

    def _object_key(self, workflow_id: str, relative: str) -> str:
        normalized = relative.replace("\\", "/")
        return f"{self.prefix}/{workflow_id}/{normalized}"

    def _split_ref(self, ref: str) -> tuple[str, str]:
        relative = ref.split("@", 1)[0]
        if relative.startswith("artifacts/"):
            relative = relative[len("artifacts/") :]
        parts = Path(relative).parts
        if len(parts) < 2:
            raise ValueError(f"artifact ref escapes store: {ref}")
        workflow_id = parts[0]
        rest = "/".join(parts[1:])
        self._validate_relative(rest)
        return workflow_id, rest

    def _validate_relative(self, relative: str) -> None:
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"artifact ref escapes store: {relative}")
