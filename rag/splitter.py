import re

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


def enhance_structure(text: str) -> str:
    # Make ordered steps easier for retrieval to preserve and surface.
    text = re.sub(r"(\d+\.\s)", r"\nStep \1", text)
    text = re.sub(r"(steps|phases|tracks)", r"\n\1:\n", text, flags=re.IGNORECASE)
    return text


def split_documents(documents):
    structured_documents = [
        Document(
            page_content=enhance_structure(document.page_content),
            metadata=document.metadata,
        )
        for document in documents
    ]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120,
        separators=["\n\n", "\n", ".", " "],
    )
    return splitter.split_documents(structured_documents)
