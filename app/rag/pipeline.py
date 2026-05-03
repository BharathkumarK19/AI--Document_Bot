import json

from rag.embeddings import get_embeddings
from rag.qa import ask_question, get_qa_chain
from rag.vectorstore import load_vectorstore


def _parse_result(answer):
    if isinstance(answer, dict):
        return answer

    if not isinstance(answer, str):
        return answer

    try:
        return json.loads(answer)
    except json.JSONDecodeError:
        return answer


class _QAChainAdapter:
    def __init__(self):
        db = load_vectorstore(get_embeddings())
        self._qa_chain = get_qa_chain(db)

    def invoke(self, payload):
        question = payload["query"]
        result = ask_question(self._qa_chain, question)
        return {
            "result": _parse_result(result["answer"]),
            "context": result["sources"],
        }


qa_chain = _QAChainAdapter()
