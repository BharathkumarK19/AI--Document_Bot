from pathlib import Path
import os
import re
import socket
import sys

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("LANGCHAIN_TRACING_V2", "false")
os.environ.pop("LANGCHAIN_API_KEY", None)
os.environ.pop("LANGSMITH_API_KEY", None)

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from evaluation.eval_dataset import dataset
from rag.embeddings import get_embeddings
from rag.qa import ask_question, get_qa_chain
from rag.vectorstore import load_vectorstore
from services.llm_service import get_llm

try:
    from langchain.evaluation import load_evaluator
except Exception:
    load_evaluator = None


def _fallback_answer(question: str, qa_chain) -> str:
    source_documents = qa_chain["retriever"].invoke(question)
    if not source_documents:
        return "No supporting context was found in the local vector store."

    return source_documents[0].page_content[:300].strip()


def _can_connect(host: str, port: int = 443, timeout: float = 3.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def run_rag(question: str, qa_chain, use_llm: bool) -> str:
    if not use_llm:
        return _fallback_answer(question, qa_chain)

    try:
        result = ask_question(qa_chain, question)
        answer = result.get("answer", "")
        return answer if isinstance(answer, str) and answer.strip() else _fallback_answer(question, qa_chain)
    except Exception as exc:
        print(f"RAG generation failed for '{question}'. Using retrieval-only fallback: {exc}")
        return _fallback_answer(question, qa_chain)


def fallback_evaluate(prediction: str, reference: str, question: str) -> dict:
    prediction_tokens = set(re.findall(r"[a-z0-9]+", prediction.lower()))
    reference_tokens = set(re.findall(r"[a-z0-9]+", reference.lower()))

    if not reference_tokens:
        return {"score": 0.0, "reasoning": "Reference answer is empty.", "method": "fallback"}

    overlap = prediction_tokens & reference_tokens
    score = round(len(overlap) / len(reference_tokens), 3)
    return {
        "score": score,
        "reasoning": f"Token overlap with reference for question '{question}': {len(overlap)}/{len(reference_tokens)}",
        "method": "fallback",
    }


def main():
    db = load_vectorstore(get_embeddings())
    qa_chain = get_qa_chain(db)
    use_llm = _can_connect("openrouter.ai")

    if not use_llm:
        print("LLM endpoint is unreachable. Using retrieval-only fallback for evaluation.")

    results = []
    for item in dataset:
        prediction = run_rag(item["question"], qa_chain, use_llm=use_llm)
        results.append(
            {
                "question": item["question"],
                "prediction": prediction,
                "ground_truth": item["answer"],
            }
        )

    evaluator = None
    if use_llm and load_evaluator is not None:
        try:
            evaluator = load_evaluator("qa", llm=get_llm(max_tokens=300))
        except Exception as exc:
            print(f"Evaluator unavailable, using fallback scoring: {exc}")
    elif load_evaluator is None:
        print("LangChain evaluator import failed, using fallback scoring.")

    scored_results = []
    for result in results:
        if evaluator is not None:
            try:
                score = evaluator.evaluate_strings(
                    prediction=result["prediction"],
                    reference=result["ground_truth"],
                    input=result["question"],
                )
            except Exception as exc:
                print(f"Evaluator failed for '{result['question']}'. Using fallback scoring: {exc}")
                score = fallback_evaluate(
                    prediction=result["prediction"],
                    reference=result["ground_truth"],
                    question=result["question"],
                )
        else:
            score = fallback_evaluate(
                prediction=result["prediction"],
                reference=result["ground_truth"],
                question=result["question"],
            )

        scored_results.append({**result, "score": score})

    for result in scored_results:
        print("\n-------------------")
        print("Q:", result["question"])
        print("Model:", result["prediction"])
        print("Correct:", result["ground_truth"])
        print("Score:", result["score"])


if __name__ == "__main__":
    main()
