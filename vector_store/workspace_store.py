import json
import os
import shutil
import uuid
from datetime import datetime, timezone

from langchain_community.vectorstores import FAISS


BASE_DIR = os.path.join("temp", "workspace_store")
DRAFTS_DIR = os.path.join(BASE_DIR, "drafts")
WORKSPACES_DIR = os.path.join(BASE_DIR, "workspaces")
MANIFEST_NAME = "manifest.json"

os.makedirs(DRAFTS_DIR, exist_ok=True)
os.makedirs(WORKSPACES_DIR, exist_ok=True)


def _draft_dir(draft_id: str) -> str:
    return os.path.join(DRAFTS_DIR, draft_id)


def _workspace_dir(workspace_id: str) -> str:
    return os.path.join(WORKSPACES_DIR, workspace_id)


def _manifest_path(base_dir: str) -> str:
    return os.path.join(base_dir, MANIFEST_NAME)


def _write_manifest(base_dir: str, payload: dict):
    with open(_manifest_path(base_dir), "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)


def _read_manifest(base_dir: str) -> dict:
    manifest_path = _manifest_path(base_dir)
    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"Workspace manifest not found at {manifest_path}.")

    with open(manifest_path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def get_draft_manifest(draft_id: str) -> dict:
    draft_dir = _draft_dir(draft_id)
    if not os.path.exists(draft_dir):
        raise FileNotFoundError(f"Draft workspace '{draft_id}' was not found.")
    return _read_manifest(draft_dir)


def create_draft_workspace(embeddings, chunks, payload: dict) -> str:
    draft_id = uuid.uuid4().hex
    draft_dir = _draft_dir(draft_id)
    os.makedirs(draft_dir, exist_ok=True)

    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(draft_dir)

    _write_manifest(
        draft_dir,
        {
            "draft_id": draft_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "draft",
            **payload,
        },
    )

    return draft_id


def accept_draft_workspace(draft_id: str) -> dict:
    draft_dir = _draft_dir(draft_id)
    if not os.path.exists(draft_dir):
        raise FileNotFoundError(f"Draft workspace '{draft_id}' was not found.")

    manifest = _read_manifest(draft_dir)
    workspace_id = uuid.uuid4().hex
    workspace_dir = _workspace_dir(workspace_id)
    shutil.move(draft_dir, workspace_dir)

    manifest.update(
        {
            "workspace_id": workspace_id,
            "accepted_at": datetime.now(timezone.utc).isoformat(),
            "status": "accepted",
        }
    )
    _write_manifest(workspace_dir, manifest)

    return manifest


def get_workspace_manifest(workspace_id: str) -> dict:
    workspace_dir = _workspace_dir(workspace_id)
    if not os.path.exists(workspace_dir):
        raise FileNotFoundError(f"Workspace '{workspace_id}' was not found.")
    return _read_manifest(workspace_dir)


def list_workspace_manifests() -> list[dict]:
    manifests = []
    for entry in os.listdir(WORKSPACES_DIR):
        entry_path = os.path.join(WORKSPACES_DIR, entry)
        if os.path.isdir(entry_path):
            try:
                manifests.append(_read_manifest(entry_path))
            except FileNotFoundError:
                continue

    manifests.sort(key=lambda item: item.get("accepted_at", item.get("created_at", "")), reverse=True)
    return manifests


def load_draft_vectorstore(draft_id: str, embeddings):
    draft_dir = _draft_dir(draft_id)
    if not os.path.exists(draft_dir):
        raise FileNotFoundError(f"Draft workspace '{draft_id}' was not found.")

    return FAISS.load_local(
        draft_dir,
        embeddings,
        allow_dangerous_deserialization=True,
    )


def load_workspace_vectorstore(workspace_id: str, embeddings):
    workspace_dir = _workspace_dir(workspace_id)
    if not os.path.exists(workspace_dir):
        raise FileNotFoundError(f"Workspace '{workspace_id}' was not found.")

    return FAISS.load_local(
        workspace_dir,
        embeddings,
        allow_dangerous_deserialization=True,
    )
