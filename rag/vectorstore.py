import os
import shutil

from langchain_community.docstore.in_memory import InMemoryDocstore
from langchain_community.vectorstores import FAISS

try:
    import faiss
except ImportError:
    from langchain_community.vectorstores.faiss import dependable_faiss_import

    faiss = dependable_faiss_import()

VECTORSTORE_DIR = "vectorstore"


def create_vectorstore(chunks, embeddings):
    return FAISS.from_documents(chunks, embeddings)


def _build_empty_vectorstore(embeddings):
    embedding_dimension = len(embeddings.embed_query("vectorstore reset probe"))
    index = faiss.IndexFlatL2(embedding_dimension)
    return FAISS(
        embedding_function=embeddings,
        index=index,
        docstore=InMemoryDocstore({}),
        index_to_docstore_id={},
    )


def _clear_vectorstore_dir():
    if not os.path.exists(VECTORSTORE_DIR):
        return

    try:
        shutil.rmtree(VECTORSTORE_DIR)
        return
    except OSError as exc:
        print(f"Failed to fully delete vector store directory, falling back to overwrite: {exc}")

    for filename in ("index.faiss", "index.pkl"):
        file_path = os.path.join(VECTORSTORE_DIR, filename)
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except OSError as exc:
            print(f"Failed to delete '{file_path}', continuing with overwrite fallback: {exc}")


def reset_vectorstore(db_or_embeddings):
    """
    Best-effort reset that supports collection-style stores and the local FAISS flow.
    """
    try:
        db_or_embeddings.delete_collection()
    except Exception:
        pass

    _clear_vectorstore_dir()

    if hasattr(db_or_embeddings, "embed_query"):
        return _build_empty_vectorstore(db_or_embeddings)

    return db_or_embeddings


def load_vectorstore(embeddings):
    if not os.path.exists(VECTORSTORE_DIR):
        raise FileNotFoundError(
            "Vector store not found at 'vectorstore'. Upload a source first."
        )

    return FAISS.load_local(
        VECTORSTORE_DIR,
        embeddings,
        allow_dangerous_deserialization=True,
    )
