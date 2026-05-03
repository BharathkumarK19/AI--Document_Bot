from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    WebBaseLoader,
    UnstructuredWordDocumentLoader
)
from langchain_core.documents import Document
from urllib.parse import parse_qs, urlparse
import os
import re

os.environ.setdefault("USER_AGENT", "VectorVault/1.0")


def clean_web_text(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text)

    junk_patterns = [
        "Home",
        "About",
        "Contact",
        "Login",
        "Sign up",
        "Privacy Policy",
        "Terms of Service",
    ]

    for junk in junk_patterns:
        cleaned = cleaned.replace(junk, "")

    return cleaned.strip()


def extract_youtube_video_id(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.lower()

    if host in {"youtu.be", "www.youtu.be"}:
        video_id = parsed.path.lstrip("/")
    elif host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
        elif parsed.path.startswith("/shorts/") or parsed.path.startswith("/embed/"):
            video_id = parsed.path.strip("/").split("/")[1]
        else:
            video_id = ""
    else:
        video_id = ""

    if not video_id:
        raise ValueError("Could not extract a YouTube video ID from the URL.")

    return video_id


def load_youtube_transcript(url: str):
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
    except ImportError as exc:
        raise ValueError(
            "youtube-transcript-api is not installed. Install dependencies before using YouTube uploads."
        ) from exc

    video_id = extract_youtube_video_id(url)

    try:
        transcript_entries = _fetch_transcript_entries(YouTubeTranscriptApi, video_id)
    except Exception as exc:
        raise ValueError(f"Failed to fetch YouTube transcript: {exc}") from exc

    transcript_text = " ".join(
        _extract_transcript_text(entry) for entry in transcript_entries if _extract_transcript_text(entry)
    )
    if not transcript_text:
        raise ValueError("No transcript text was available for this YouTube video.")

    return [
        Document(
            page_content=transcript_text,
            metadata={
                "source": url,
                "video_id": video_id,
                "content_type": "youtube_transcript",
            },
        )
    ]


def _fetch_transcript_entries(api_class, video_id: str):
    if hasattr(api_class, "get_transcript"):
        return api_class.get_transcript(video_id)

    api_client = api_class()

    if hasattr(api_client, "fetch"):
        return api_client.fetch(video_id)

    if hasattr(api_client, "list"):
        transcript_list = api_client.list(video_id)
        try:
            transcript = transcript_list.find_transcript(["en"])
        except Exception:
            transcript = transcript_list.find_generated_transcript(["en"])
        return transcript.fetch()

    raise ValueError("Unsupported youtube-transcript-api version.")


def _extract_transcript_text(entry) -> str:
    if isinstance(entry, dict):
        return entry.get("text", "").strip()

    text = getattr(entry, "text", "")
    return text.strip() if isinstance(text, str) else ""


def load_documents(source_type: str, source: str):
    """
    Load documents from different input types.

    Args:
        source_type: 'pdf', 'txt', 'web', 'youtube', 'docx'
        source: file path or URL

    Returns:
        List of documents
    """

    if source_type == "pdf":
        if not os.path.exists(source):
            raise ValueError("PDF file not found.")
        loader = PyPDFLoader(source)

    elif source_type == "txt":
        if not os.path.exists(source):
            raise ValueError("Text file not found.")
        loader = TextLoader(source)

    elif source_type == "docx":
        if not os.path.exists(source):
            raise ValueError("Word file not found.")
        loader = UnstructuredWordDocumentLoader(source)

    elif source_type == "web":
        loader = WebBaseLoader(source)
        documents = loader.load()
        for doc in documents:
            doc.page_content = clean_web_text(doc.page_content)
        if not documents:
            raise ValueError("No content could be extracted from the source.")
        return documents

    elif source_type == "youtube":
        documents = load_youtube_transcript(source)
        if not documents:
            raise ValueError("No content could be extracted from the source.")
        return documents

    else:
        raise ValueError(f"Unsupported source type: {source_type}")

    documents = loader.load()

    if not documents:
        raise ValueError("No content could be extracted from the source.")

    return documents
