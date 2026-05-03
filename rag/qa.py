from contextlib import nullcontext

from dotenv import load_dotenv
from langchain_core.tracers.context import tracing_v2_enabled
import os
try:
    from langchain_openai import ChatOpenAI
except ImportError:
    from langchain_community.chat_models import ChatOpenAI

from rag.prompt import get_default_prompt

load_dotenv()


def _tracing_enabled() -> bool:
    return os.getenv("LANGCHAIN_TRACING_V2", "").strip().lower() not in {"0", "false", "no", "off"}


def get_llm():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is not set in the environment.")

    return ChatOpenAI(
        openai_api_key=api_key,
        openai_api_base="https://openrouter.ai/api/v1",
        model_name="openai/gpt-oss-20b:free",

        temperature=0.2,
        max_tokens=512,
        request_timeout=60,

        default_headers={
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "RAG-App"
        }
    )


def get_qa_chain(db, k: int = 8):
    return {
        "retriever": db.as_retriever(search_type="mmr", search_kwargs={"k": k}),
        "llm": get_llm(),
        "prompt": get_default_prompt(),
    }


def _get_tracing_context():
    if not _tracing_enabled():
        return nullcontext()

    api_key = os.getenv("LANGCHAIN_API_KEY") or os.getenv("LANGSMITH_API_KEY")
    if not api_key:
        return nullcontext()

    project_name = os.getenv("LANGCHAIN_PROJECT") or os.getenv("LANGSMITH_PROJECT") or "VectorVault"
    return tracing_v2_enabled(project_name=project_name, tags=["vectorvault", "rag", "qa"])


def ask_question(qa_chain, question: str):
    with _get_tracing_context():
        source_documents = qa_chain["retriever"].invoke(question)
        print("\n--- RETRIEVED CONTEXT ---")
        for doc in source_documents:
            print(doc.page_content[:300])
        context = "\n\n".join(doc.page_content for doc in source_documents)
        prompt = qa_chain["prompt"].format(context=context, question=question)
        response = qa_chain["llm"].invoke(prompt)
        print("\n--- ANSWER ---")
        print(response.content)

    return {
        "answer": response.content,
        "sources": [
            doc.page_content for doc in source_documents
        ]
    }
