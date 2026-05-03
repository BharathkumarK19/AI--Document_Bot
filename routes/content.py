from fastapi import APIRouter, File, Form, UploadFile

from services.content_service import (
    evaluate_usefulness_payload,
    extract_topic_payload,
    generate_suggested_questions,
    process_source,
    _build_context,
    _filter_chunks,
    _load_source_documents,
    _select_best_chunks,
)
from rag.splitter import split_documents


router = APIRouter()


@router.post("/extract-topic")
async def extract_topic(
    source_type: str = Form(...),
    file: UploadFile | None = File(default=None),
    url: str | None = Form(default=None),
    text: str | None = Form(default=None),
):
    normalized, documents, source_value, file_path = _load_source_documents(source_type, file=file, url=url, text=text)
    try:
        chunks = split_documents(documents)
        context = _build_context(_select_best_chunks(_filter_chunks(chunks) or chunks))
        return extract_topic_payload(context, source_value, normalized)
    finally:
        from services.content_service import _cleanup_file

        _cleanup_file(file_path)


@router.post("/process-content")
async def process_content(
    source_type: str = Form(...),
    file: UploadFile | None = File(default=None),
    url: str | None = Form(default=None),
    text: str | None = Form(default=None),
):
    print("Request received at /process-content")
    return process_source(source_type=source_type, file=file, url=url, text=text)


@router.post("/evaluate-usefulness")
async def evaluate_usefulness(payload: dict):
    context = payload.get("context", "")
    topic = payload.get("topic", "")
    steps = payload.get("steps", [])
    return evaluate_usefulness_payload(topic, steps, context)


@router.post("/suggest-questions")
async def suggest_questions(payload: dict):
    context = payload.get("context", "")
    topic = payload.get("topic", "")
    steps = payload.get("steps", [])
    return generate_suggested_questions(topic, steps, context)


@router.post("/upload")
async def upload_legacy(
    source_type: str = Form(...),
    file: UploadFile | None = File(default=None),
    url: str | None = Form(default=None),
    text: str | None = Form(default=None),
):
    return await process_content(source_type=source_type, file=file, url=url, text=text)
