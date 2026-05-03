from pathlib import Path
import socket
import sys
import json
import re

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.rag.pipeline import qa_chain
from evaluation.eval_dataset import dataset

load_dotenv()

DATASET_NAME = "rag-eval-dataset"

# -------------------------
# Evaluators (SAFE ADDITION)
# -------------------------

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from langchain_openai import ChatOpenAI

semantic_model = SentenceTransformer("all-MiniLM-L6-v2")

import os

judge_llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base=os.getenv("OPENAI_API_BASE"),
)


def semantic_similarity(run, example):
    reference = example.outputs.get("answer", "")
    predicted = run.outputs.get("answer", "")

    if not reference or not predicted:
        return {"score": 0.0}

    emb1 = semantic_model.encode([reference])
    emb2 = semantic_model.encode([predicted])

    score = cosine_similarity(emb1, emb2)[0][0]

    return {"score": round(float(score), 4)}


def safe_parse(text):
    try:
        return json.loads(text)
    except:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise


def faithfulness_llm(run, example):
    question = example.inputs.get("question", "")
    answer = run.outputs.get("answer", "")

    if not answer:
        return {"score": 0.0}

    prompt = f"""
You are evaluating whether the answer is factually correct and grounded.

Question:
{question}

Answer:
{answer}

Return ONLY valid JSON. No explanation outside JSON.

Format:
{{
  "score": number between 0 and 1,
  "reason": "short explanation"
}}
"""

    try:
        res = judge_llm.invoke(prompt)
        parsed = safe_parse(res.content)

        return {
            "score": round(parsed.get("score", 0.0), 4),
            "reason": parsed.get("reason", "")
        }

    except Exception:
        return {"score": 0.0, "reason": "parsing_error"}

def context_faithfulness(run, example):
    answer = run.outputs.get("answer", "")
    context = run.outputs.get("context", [])

    if not answer or not context:
        return {"score": 0.0, "reason": "missing_context"}

    # Join context
    context_text = "\n".join(context)
    print("CONTEXT:", context_text[:500])
    print("ANSWER:", answer)

    prompt = f"""
You are evaluating whether the answer is supported by the provided context.

Context:
{context_text}

Answer:
{answer}

Instructions:
- If the answer is clearly supported by the context → high score
- If partially supported → medium score
- If not supported → low score
- Do NOT require exact wording match

Return ONLY JSON:
{{
  "score": number between 0 and 1,
  "reason": "short explanation"
}}
"""

    try:
        res = judge_llm.invoke(prompt)
        parsed = safe_parse(res.content)

        return {
            "score": round(parsed.get("score", 0.0), 4),
            "reason": parsed.get("reason", "")
        }

    except Exception:
        return {"score": 0.0, "reason": "parsing_error"}
# -------------------------
# Existing code (unchanged)
# -------------------------

def _can_connect(host: str, port: int = 443, timeout: float = 3.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def ensure_dataset(client):
    if not client.has_dataset(dataset_name=DATASET_NAME):
        client.create_dataset(
            DATASET_NAME,
            description="Evaluation dataset for the VectorVault RAG pipeline.",
        )

    examples = list(client.list_examples(dataset_name=DATASET_NAME))

    if len(examples) > 0:
        print(f"Deleting {len(examples)} existing examples from dataset.")
        for example in examples:
            client.delete_example(example.id)

    if not dataset or len(dataset) == 0:
        raise ValueError(
            "evaluation/eval_dataset.py is empty. Add at least 1 example."
        )

    client.create_examples(
        dataset_name=DATASET_NAME,
        inputs=[{"question": item["question"]} for item in dataset],
        outputs=[{"answer": item["answer"]} for item in dataset],
    )
    print(f"Seeded {len(dataset)} examples into dataset.")


def extract_answer(output):
    if isinstance(output, dict):
        return (
            output.get("core_insight")
            or output.get("overview")
            or output.get("why_useful")
            or str(output)
        )
    return output


def rag_pipeline(inputs):
    result = qa_chain.invoke({"query": inputs["question"]})

    return {
        "answer": extract_answer(result["result"]),
        "context": result.get("context", [])   # 👈 THIS IS THE KEY LINE
    }


def main():
    if not _can_connect("api.smith.langchain.com"):
        print("LangSmith connection failed")
        return

    try:
        from langsmith import Client
        from langsmith.evaluation import evaluate
        from langsmith.utils import LangSmithConnectionError

        client = Client()
        ensure_dataset(client)

        results = evaluate(
            rag_pipeline,
            data=DATASET_NAME,
            evaluators=[semantic_similarity, faithfulness_llm,context_faithfulness],
            client=client,
        )

        print(results)

    except LangSmithConnectionError as exc:
        print(f"LangSmith connection failed: {exc}")


if __name__ == "__main__":
    main()
