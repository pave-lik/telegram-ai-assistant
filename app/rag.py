from pathlib import Path

from app.config import KNOWLEDGE_DIR, UPLOADS_DIR


def _text_files() -> list[Path]:
    return sorted(KNOWLEDGE_DIR.glob("*.txt")) + sorted(UPLOADS_DIR.glob("*.txt"))


def load_documents() -> list[dict]:
    documents = []

    for file_path in _text_files():
        text = file_path.read_text(encoding="utf-8")

        documents.append({"source": file_path.name, "content": text})

    return documents


def search_knowledge(query: str, limit: int = 3) -> list[dict]:
    documents = load_documents()
    query_words = set(query.lower().split())

    scored_docs = []

    for doc in documents:
        content_lower = doc["content"].lower()

        score = sum(1 for word in query_words if word in content_lower)

        if score > 0:
            scored_docs.append(
                {"source": doc["source"], "content": doc["content"], "score": score}
            )

    scored_docs.sort(key=lambda x: x["score"], reverse=True)

    return scored_docs[:limit]


def build_context(query: str) -> str:
    results = search_knowledge(query)

    if not results:
        return ""

    context_parts = []

    for item in results:
        context_parts.append(f"Source: {item['source']}\n{item['content']}")

    return "\n\n---\n\n".join(context_parts)


def get_sources() -> list[str]:
    return [file.name for file in _text_files()]


def add_note(filename: str, content: str) -> str:
    safe_name = Path(filename.strip().replace(" ", "_")).name

    if not safe_name or safe_name in {".", ".."}:
        raise ValueError("A valid filename is required")

    if not safe_name.endswith(".txt"):
        safe_name += ".txt"

    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    file_path = UPLOADS_DIR / safe_name
    file_path.write_text(content, encoding="utf-8")

    return file_path.name
