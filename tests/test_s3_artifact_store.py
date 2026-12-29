from __future__ import annotations

import os
from pathlib import Path

import pytest

from orchestrator.artifacts import ArtifactStore, create_artifact_store
from orchestrator.errors import ArtifactStoreConfigError, ArtifactStoreError, WorkflowExistsError
from orchestrator.s3_artifacts import FakeS3Client, S3ArtifactStore


def test_default_factory_uses_local_store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MAS_ARTIFACT_STORE", raising=False)
    store = create_artifact_store(tmp_path / "artifacts")
    assert isinstance(store, ArtifactStore)
    ref = store.write_text("wf-local", "doc/v1/product_doc.md", "hello")
    assert ref["ref"] == "artifacts/wf-local/doc/v1/product_doc.md"
    assert store.read_text(ref["ref"]) == "hello"


def test_explicit_root_keeps_local_even_if_s3_requested(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MAS_ARTIFACT_STORE", "s3")
    store = create_artifact_store(tmp_path / "artifacts")
    assert isinstance(store, ArtifactStore)


def test_s3_store_requires_bucket(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAS_ARTIFACT_STORE", "s3")
    monkeypatch.delenv("MAS_S3_BUCKET", raising=False)
    with pytest.raises(ArtifactStoreConfigError, match="MAS_S3_BUCKET"):
        create_artifact_store()


def test_s3_fake_round_trip_and_claim() -> None:
    store = S3ArtifactStore(client=FakeS3Client(), prefix="artifacts")
    store.claim_workflow("wf-s3")
    ref = store.write_json("wf-s3", "final_report.json", {"ok": True})
    assert ref["ref"] == "artifacts/wf-s3/final_report.json"
    assert store.read_json(ref["ref"]) == {"ok": True}
    with pytest.raises(WorkflowExistsError):
        store.claim_workflow("wf-s3")


def test_s3_unavailable_does_not_fallback_to_local(tmp_path: Path) -> None:
    store = S3ArtifactStore(client=FakeS3Client(fail=True), prefix="artifacts")
    with pytest.raises(ArtifactStoreError, match="unavailable"):
        store.write_text("wf-s3-fail", "doc/v1/product_doc.md", "hello")
    assert not (tmp_path / "artifacts" / "wf-s3-fail").exists()


def test_s3_ref_cannot_escape_store() -> None:
    store = S3ArtifactStore(client=FakeS3Client(), prefix="artifacts")
    with pytest.raises(ValueError, match="escapes store"):
        store.read_text("artifacts/wf-s3/../secret.txt")


def test_unsupported_backend_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAS_ARTIFACT_STORE", "redis")
    with pytest.raises(ArtifactStoreConfigError, match="unsupported"):
        create_artifact_store()


@pytest.mark.s3_integration
def test_real_s3_round_trip() -> None:
    store = create_artifact_store()
    workflow_id = "wf-s3-real"
    store.claim_workflow(workflow_id)
    ref = store.write_text(workflow_id, "doc/v1/product_doc.md", "real-s3")
    assert store.read_text(ref["ref"]) == "real-s3"
    assert os.environ.get("MAS_S3_BUCKET")
