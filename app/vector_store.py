from functools import lru_cache

import chromadb
from sentence_transformers import SentenceTransformer

from app.config import CHROMA_DIR, KNOWLEDGE_DIR, UPLOADS_DIR

COLLECTION_NAME = "knowledge_base"


@lru_cache
def get_model() -> SentenceTransformer:
    return SentenceTransformer("all-MiniLM-L6-v2")


@lru_cache
def get_collection():
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(name=COLLECTION_NAME)


def load_text_files() -> list[dict]:
    documents = []

    file_paths = sorted(KNOWLEDGE_DIR.glob("*.txt")) + sorted(UPLOADS_DIR.glob("*.txt"))
    for file_path in file_paths:
        text = file_path.read_text(encoding="utf-8")

        if text.strip():
            documents.append(
                {
                    "id": str(file_path.relative_to(KNOWLEDGE_DIR)),
                    "source": file_path.name,
                    "content": text,
                }
            )

    return documents


def rebuild_vector_store() -> int:
    docs = load_text_files()
    collection = get_collection()
    model = get_model()

    existing = collection.get()

    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    for doc in docs:
        embedding = model.encode(doc["content"]).tolist()

        collection.add(
            ids=[doc["id"]],
            embeddings=[embedding],
            documents=[doc["content"]],
            metadatas=[{"source": doc["source"]}],
        )

    return len(docs)


def semantic_search(query: str, limit: int = 3) -> list[dict]:
    collection = get_collection()

    if collection.count() == 0:
        return []

    query_embedding = get_model().encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(limit, collection.count()),
    )

    output = []

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    for doc, meta in zip(documents, metadatas, strict=True):
        output.append({"source": meta.get("source"), "content": doc})

    return output


def build_semantic_context(query: str) -> str:
    results = semantic_search(query)

    if not results:
        return ""

    parts = []

    for item in results:
        parts.append(f"Source: {item['source']}\n{item['content']}")

    return "\n\n---\n\n".join(parts)
