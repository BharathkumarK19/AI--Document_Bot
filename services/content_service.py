import os
import re
import shutil
import uuid
from typing import Any

from fastapi import HTTPException, UploadFile

from rag.embeddings import get_embeddings
from rag.loader import load_documents
from rag.splitter import split_documents
from rag.vectorstore import VECTORSTORE_DIR, reset_vectorstore
from services.llm_service import invoke_json
from vector_store.workspace_store import create_draft_workspace


UPLOAD_DIR = "temp"
SOURCE_LABELS = {
    "pdf": "PDF",
    "docx": "PDF",
    "txt": "Query",
    "text": "Query",
    "web": "Query",
    "youtube": "YouTube",
}

os.makedirs(UPLOAD_DIR, exist_ok=True)


def _cleanup_file(path: str | None):
    if path and os.path.exists(path):
        os.remove(path)


def _normalize_source_type(source_type: str) -> str:
    normalized = (source_type or "").strip().lower()
    if normalized == "text":
        return "txt"
    return normalized


def _save_uploaded_file(file: UploadFile) -> str:
    filename = os.path.basename(file.filename or "")
    if not filename:
        raise HTTPException(status_code=400, detail="Uploaded file has no name.")

    temp_name = f"{uuid.uuid4()}-{filename}"
    file_path = os.path.join(UPLOAD_DIR, temp_name)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return file_path


def _load_source_documents(
    source_type: str,
    file: UploadFile | None = None,
    url: str | None = None,
    text: str | None = None,
):
    file_path = None
    normalized = _normalize_source_type(source_type)

    try:
        if normalized in {"pdf", "docx", "txt"}:
            if normalized == "txt" and text and text.strip():
                temp_txt = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}.txt")
                with open(temp_txt, "w", encoding="utf-8") as handle:
                    handle.write(text.strip())
                file_path = temp_txt
            else:
                if file is None:
                    raise HTTPException(status_code=400, detail="A file is required for this source type.")
                file_path = _save_uploaded_file(file)

            documents = load_documents(normalized, file_path)
            source_value = file.filename if file and file.filename else "Text Input"
        elif normalized in {"web", "youtube"}:
            if not url or not url.strip():
                raise HTTPException(status_code=400, detail="A URL is required for this source type.")
            documents = load_documents(normalized, url.strip())
            source_value = url.strip()
        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid source type. Use pdf, docx, txt, web, youtube, or text.",
            )

        return normalized, documents, source_value, file_path
    finally:
        if file is not None:
            file.file.close()


def _filter_chunks(chunks, min_length: int = 180):
    return [chunk for chunk in chunks if len(chunk.page_content.strip()) >= min_length]


def _select_best_chunks(chunks, k: int = 6):
    return sorted(chunks, key=lambda chunk: len(chunk.page_content), reverse=True)[:k]


def _build_context(chunks, max_chars: int = 4500) -> str:
    parts: list[str] = []
    current_length = 0

    for chunk in chunks:
        text = chunk.page_content.strip()
        if not text:
            continue

        remaining = max_chars - current_length
        if remaining <= 0:
            break

        snippet = text[:remaining]
        parts.append(snippet)
        current_length += len(snippet) + 2

    return "\n\n".join(parts)


def _derive_topic_from_text(context: str) -> str:
    compact = re.sub(r"\s+", " ", context).strip()
    if not compact:
        return "Topic Overview"

    candidates = re.findall(r"\b[A-Za-z][A-Za-z0-9\-]{3,}\b", compact)
    if not candidates:
        return "Topic Overview"

    first_words = " ".join(candidates[:5]).title()
    return first_words if len(first_words) <= 72 else " ".join(candidates[:3]).title()


def _fallback_topic(context: str, source_value: str, source_type: str) -> dict[str, Any]:
    topic = _derive_topic_from_text(context)
    if source_type == "youtube" and "youtube" in source_value.lower():
        topic = topic or "YouTube Learning Topic"

    return {
        "topic": topic or "Topic Overview",
        "source": SOURCE_LABELS.get(source_type, "Query"),
        "confidence": 68,
    }


def _normalize_topic_payload(payload: dict[str, Any], source_type: str, context: str) -> dict[str, Any]:
    fallback = _fallback_topic(context, "", source_type)
    return {
        "topic": str(payload.get("topic") or fallback["topic"]),
        "source": str(payload.get("source") or SOURCE_LABELS.get(source_type, fallback["source"])),
        "confidence": max(0, min(100, int(payload.get("confidence", fallback["confidence"])))),
    }


def extract_topic_payload(context: str, source_value: str, source_type: str):
    prompt = f"""
You are extracting the topic of a learning source.
Read the source excerpt and return valid JSON only in this exact shape:
{{
  "topic": "short precise topic title",
  "source": "YouTube | PDF | Query",
  "confidence": 0
}}

Rules:
- Keep topic under 10 words
- Infer the best source label from the source type
- Confidence must be an integer from 0 to 100

Source type: {source_type}
Original source: {source_value}
Excerpt:
{context}
"""

    raw_payload = invoke_json(
        prompt,
        fallback=lambda: _fallback_topic(context, source_value, source_type),
        max_tokens=180,
    )
    return _normalize_topic_payload(raw_payload, source_type, context)


def _fallback_analysis(topic_payload: dict[str, Any], context: str) -> dict[str, Any]:
    topic = topic_payload["topic"]
    first_line = context.split(".")[0].strip() or "This topic follows a clear learning sequence."

    return {
        "topic": topic,
        "source": topic_payload["source"],
        "confidence": topic_payload["confidence"],
        "overview": first_line[:220],
        "insight": f"{topic} becomes easier when you see its pipeline end to end.",
        "analogy": f"Think of {topic} as a system moving information through clear stages.",
        "steps": [
            {"id": "1", "title": "Input", "desc": "Start from the source content and identify the core signal."},
            {"id": "2", "title": "Encode", "desc": "Turn raw information into a machine-usable representation."},
            {"id": "3", "title": "Process", "desc": "Apply the main transformation or reasoning step."},
            {"id": "4", "title": "Output", "desc": "Produce the final interpretation or result."},
        ],
        "core_insight": f"The system transforms raw input about {topic} into a usable outcome.",
    }


def _normalize_steps(steps: Any) -> list[dict[str, str]]:
    fallback_steps = [
        {"id": "1", "title": "Input", "desc": "Start from the source content and identify the core signal."},
        {"id": "2", "title": "Encode", "desc": "Turn raw information into a machine-usable representation."},
        {"id": "3", "title": "Process", "desc": "Apply the main transformation or reasoning step."},
        {"id": "4", "title": "Output", "desc": "Produce the final interpretation or result."},
    ]

    if not isinstance(steps, list) or not steps:
        return fallback_steps

    normalized = []
    for index, step in enumerate(steps[:4], start=1):
        if not isinstance(step, dict):
            continue
        normalized.append(
            {
                "id": str(index),
                "title": str(step.get("title") or fallback_steps[index - 1]["title"]),
                "desc": str(step.get("desc") or step.get("description") or fallback_steps[index - 1]["desc"]),
            }
        )

    while len(normalized) < 4:
        normalized.append(fallback_steps[len(normalized)])

    return normalized


def _normalize_workspace_payload(payload: dict[str, Any], topic_payload: dict[str, Any], context: str) -> dict[str, Any]:
    fallback = _fallback_analysis(topic_payload, context)
    return {
        "topic": str(payload.get("topic") or topic_payload["topic"]),
        "source": str(payload.get("source") or topic_payload["source"]),
        "confidence": max(0, min(100, int(payload.get("confidence", topic_payload["confidence"])))),
        "overview": str(payload.get("overview") or fallback["overview"]),
        "insight": str(payload.get("insight") or fallback["insight"]),
        "analogy": str(payload.get("analogy") or fallback["analogy"]),
        "core_insight": str(payload.get("core_insight") or fallback["core_insight"]),
        "steps": _normalize_steps(payload.get("steps")),
    }


def generate_learning_workspace(topic_payload: dict[str, Any], context: str):
    prompt = f"""
You are designing a production-quality learning workspace for an AI study platform.
Return valid JSON only in this exact shape:
{{
  "topic": "string",
  "source": "string",
  "confidence": 0,
  "overview": "string",
  "insight": "string",
  "analogy": "string",
  "core_insight": "string",
  "steps": [
    {{"id": "1", "title": "Input", "desc": "string"}}
  ]
}}

Rules:
- Return exactly 4 steps
- Step titles should be 1 to 3 words
- Keep every description concise but specific
- Make the explanation beginner friendly without losing technical meaning
- Preserve the provided topic unless clearly wrong
- Confidence must be an integer 0-100

Topic payload:
{topic_payload}

Source excerpt:
{context}
"""

    raw_payload = invoke_json(
        prompt,
        fallback=lambda: _fallback_analysis(topic_payload, context),
        max_tokens=750,
    )
    return _normalize_workspace_payload(raw_payload, topic_payload, context)


def _fallback_usefulness(topic: str) -> dict[str, Any]:
    return {
        "score": 82,
        "reasoning": [
            f"Helps explain the full {topic} pipeline.",
            "Makes abstract ideas easier to visualize.",
            "Supports beginner-to-intermediate learning.",
        ],
    }


def _normalize_usefulness(payload: dict[str, Any], topic: str) -> dict[str, Any]:
    fallback = _fallback_usefulness(topic)
    reasoning = payload.get("reasoning", fallback["reasoning"])
    if not isinstance(reasoning, list) or not reasoning:
        reasoning = fallback["reasoning"]

    normalized_reasoning = [str(item) for item in reasoning[:3]]
    while len(normalized_reasoning) < 3:
        normalized_reasoning.append(fallback["reasoning"][len(normalized_reasoning)])

    return {
        "score": max(0, min(100, int(payload.get("score", fallback["score"])))),
        "reasoning": normalized_reasoning,
    }


def evaluate_usefulness_payload(topic: str, steps: list[dict[str, Any]], context: str):
    prompt = f"""
You evaluate how useful a learning workspace is.
Return valid JSON only in this exact shape:
{{
  "score": 0,
  "reasoning": ["string", "string", "string"]
}}

Rules:
- Score is an integer from 0 to 100
- Return exactly 3 reasoning bullets
- Keep each bullet practical and learner-focused

Topic: {topic}
Steps: {steps}
Source excerpt: {context}
"""

    raw_payload = invoke_json(prompt, fallback=lambda: _fallback_usefulness(topic), max_tokens=220)
    return _normalize_usefulness(raw_payload, topic)


def _fallback_suggestions(steps: list[dict[str, Any]]) -> dict[str, Any]:
    step_title = steps[1]["title"] if len(steps) > 1 else "the main process"
    return {
        "questions": [
            "Explain this in simple terms",
            "Give a real-world example",
            "Where is this used in practice?",
            f"Break down {step_title.lower()}",
        ],
    }


def _normalize_suggestions(payload: dict[str, Any], steps: list[dict[str, Any]]) -> dict[str, Any]:
    fallback = _fallback_suggestions(steps)
    questions = payload.get("questions", fallback["questions"])
    if not isinstance(questions, list) or not questions:
        questions = fallback["questions"]

    normalized = [str(item) for item in questions[:4]]
    while len(normalized) < 4:
        normalized.append(fallback["questions"][len(normalized)])

    return {"questions": normalized}


def generate_suggested_questions(topic: str, steps: list[dict[str, Any]], context: str):
    prompt = f"""
You generate helpful follow-up questions for a learner.
Return valid JSON only in this exact shape:
{{
  "questions": ["string", "string", "string", "string"]
}}

Rules:
- Return exactly 4 questions
- Questions should be short, clickable, and useful for chat
- Mix beginner explanation, practical application, and step-level clarification

Topic: {topic}
Steps: {steps}
Source excerpt: {context}
"""

    raw_payload = invoke_json(prompt, fallback=lambda: _fallback_suggestions(steps), max_tokens=180)
    return _normalize_suggestions(raw_payload, steps)


def process_source(
    source_type: str,
    file: UploadFile | None = None,
    url: str | None = None,
    text: str | None = None,
):
    normalized, documents, source_value, file_path = _load_source_documents(source_type, file=file, url=url, text=text)

    try:
        chunks = split_documents(documents)
        if not chunks:
            raise HTTPException(status_code=400, detail="No searchable content found.")

        embeddings = get_embeddings()
        db = reset_vectorstore(embeddings)
        db.add_documents(chunks)
        db.save_local(VECTORSTORE_DIR)
        print("Vector DB cleared and rebuilt with new data")

        candidate_chunks = _filter_chunks(chunks) or chunks
        best_chunks = _select_best_chunks(candidate_chunks)
        context = _build_context(best_chunks)

        topic_payload = extract_topic_payload(context, source_value, normalized)
        workspace_payload = generate_learning_workspace(topic_payload, context)
        usefulness = evaluate_usefulness_payload(workspace_payload["topic"], workspace_payload["steps"], context)
        suggestions = generate_suggested_questions(workspace_payload["topic"], workspace_payload["steps"], context)

        draft_id = create_draft_workspace(
            embeddings=embeddings,
            chunks=chunks,
            payload={
                **workspace_payload,
                "usefulness": usefulness,
                "suggestions": suggestions["questions"],
                "source_value": source_value,
                "source_type": normalized,
            },
        )

        return {
            **workspace_payload,
            "usefulness": usefulness,
            "suggestions": suggestions["questions"],
            "draft_id": draft_id,
            "workspace_id": None,
        }
    finally:
        _cleanup_file(file_path)
