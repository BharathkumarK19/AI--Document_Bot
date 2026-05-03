import logging
from typing import Any

from services.llm_service import invoke_json
from vector_store.workspace_store import (
    accept_draft_workspace,
    get_draft_manifest,
    get_workspace_manifest,
    list_workspace_manifests,
    load_draft_vectorstore,
    load_workspace_vectorstore,
)
from rag.embeddings import get_embeddings


logger = logging.getLogger(__name__)


def accept_workspace(draft_id: str):
    return accept_draft_workspace(draft_id)


def list_workspaces():
    return list_workspace_manifests()


def get_workspace(workspace_id: str):
    return get_workspace_manifest(workspace_id)


def _fallback_answer(question: str, context_docs: list[dict[str, Any]]) -> dict[str, Any]:
    if not context_docs:
        return {
            "answer": "I could not find grounded evidence in this workspace for that question.",
            "confidence": 25,
            "sources": [],
        }

    first = context_docs[0]["snippet"]
    return {
        "answer": f"Based on the stored material, the strongest evidence points to: {first}",
        "confidence": 62,
        "sources": context_docs[:3],
    }


def _load_search_context(workspace_id: str | None, draft_id: str | None):
    embeddings = get_embeddings()

    if workspace_id:
        logger.info("Loading accepted workspace context for workspace_id=%s", workspace_id)
        return (
            load_workspace_vectorstore(workspace_id, embeddings),
            get_workspace_manifest(workspace_id),
            "workspace",
            workspace_id,
        )

    if draft_id:
        logger.info("Loading draft workspace context for draft_id=%s", draft_id)
        return (
            load_draft_vectorstore(draft_id, embeddings),
            get_draft_manifest(draft_id),
            "draft",
            draft_id,
        )

    raise ValueError("Either workspace_id or draft_id is required.")


def ask_workspace(question: str, workspace_id: str | None = None, draft_id: str | None = None):
    db, manifest, context_kind, context_id = _load_search_context(workspace_id, draft_id)
    docs = db.similarity_search(question, k=4)
    source_payload = [
        {
            "snippet": doc.page_content[:220],
            "metadata": doc.metadata,
        }
        for doc in docs
    ]
    context = "\n\n".join(doc.page_content for doc in docs)
    logger.info(
        "Incoming question for %s=%s: %s",
        context_kind,
        context_id,
        question,
    )
    logger.info("Retrieved %s supporting chunks.", len(source_payload))
    print("Incoming question:", question)
    print("Context:", context[:1200] if context else "[no context found]")

    prompt = f"""
You answer questions for a learning vault. Use only the retrieved context.
Return valid JSON only in this exact shape:
{{
  "answer": "string",
  "confidence": 0,
  "sources": [
    {{"snippet": "string", "metadata": {{"source": "string"}}}}
  ]
}}

Rules:
- Answer only from the retrieved context
- If the context is insufficient, say that clearly
- Confidence must be an integer 0-100
- Return 1 to 4 source items

Workspace topic: {manifest.get("topic")}
Question: {question}
Retrieved context:
{context}

Source payload:
{source_payload}
"""

    response = invoke_json(
        prompt,
        fallback=lambda: _fallback_answer(question, source_payload),
        max_tokens=420,
    )

    if "sources" not in response or not response["sources"]:
        response["sources"] = source_payload[:3]

    response.setdefault("answer", "I could not generate a reliable answer for that question.")
    response["confidence"] = max(0, min(100, int(response.get("confidence", 0))))
    response["mode"] = context_kind
    print("LLM response:", response)
    logger.info("Answer generated for %s=%s with confidence=%s", context_kind, context_id, response["confidence"])

    return response
