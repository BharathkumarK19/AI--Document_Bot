import json
import logging
import os
from contextlib import nullcontext
from typing import Any, Callable

from dotenv import load_dotenv
from langchain_core.tracers.context import tracing_v2_enabled
try:
    from langchain_openai import ChatOpenAI
except ImportError:
    from langchain_community.chat_models import ChatOpenAI


load_dotenv()
logger = logging.getLogger(__name__)


class LLMUnavailableError(RuntimeError):
    pass


def _tracing_enabled() -> bool:
    return os.getenv("LANGCHAIN_TRACING_V2", "").strip().lower() not in {"0", "false", "no", "off"}


def _get_langsmith_api_key() -> str | None:
    return os.getenv("LANGCHAIN_API_KEY") or os.getenv("LANGSMITH_API_KEY")


def _get_tracing_context(tags: list[str] | None = None):
    if not _tracing_enabled():
        return nullcontext()

    if not _get_langsmith_api_key():
        return nullcontext()

    project_name = os.getenv("LANGCHAIN_PROJECT") or os.getenv("LANGSMITH_PROJECT") or "VectorVault"
    return tracing_v2_enabled(project_name=project_name, tags=tags)


def _get_api_key() -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise LLMUnavailableError("OPENROUTER_API_KEY is not set in the environment.")
    return api_key


def get_llm(temperature: float = 0.2, max_tokens: int = 900):
    api_key = _get_api_key()
    return ChatOpenAI(
        openai_api_key=api_key,
        openai_api_base="https://openrouter.ai/api/v1",
        model_name=os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-20b:free"),
        temperature=temperature,
        max_tokens=max_tokens,
        request_timeout=90,
        default_headers={
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "VectorVault 2.0",
        },
    )


def clean_json_response(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 3:
            cleaned = "\n".join(lines[1:-1]).strip()
    return cleaned


def parse_json_response(text: str) -> Any:
    cleaned = clean_json_response(text)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise


def invoke_json(prompt: str, fallback: Callable[[], Any], max_tokens: int = 900):
    try:
        llm = get_llm(max_tokens=max_tokens)
        with _get_tracing_context(tags=["vectorvault", "llm", "json"]):
            response = llm.invoke(prompt)
        return parse_json_response(response.content)
    except Exception as exc:
        logger.exception("LLM JSON invocation failed: %s", exc)
        return fallback()
