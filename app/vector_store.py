from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

KNOWLEDGE_DIR = Path("knowledge")
CHROMA_DIR = "chroma_db"
COLLECTION_NAME = "knowledge_base"

model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path=CHROMA_DIR)
collection = client.get_or_create_collection(name=COLLECTION_NAME)


def load_text_files():
    documents = []

    for file_path in KNOWLEDGE_DIR.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8")

        if text.strip():
            documents.append({
                "id": file_path.stem,
                "source": file_path.name,
                "content": text
            })

    return documents


def rebuild_vector_store():
    docs = load_text_files()

    existing = collection.get()

    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    for doc in docs:
        embedding = model.encode(doc["content"]).tolist()

        collection.add(
            ids=[doc["id"]],
            embeddings=[embedding],
            documents=[doc["content"]],
            metadatas=[{"source": doc["source"]}]
        )

    return len(docs)


def semantic_search(query: str, limit: int = 3):
    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=limit
    )

    output = []

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    for doc, meta in zip(documents, metadatas):
        output.append({
            "source": meta.get("source"),
            "content": doc
        })

    return output


def build_semantic_context(query: str) -> str:
    results = semantic_search(query)

    if not results:
        return ""

    parts = []

    for item in results:
        parts.append(
            f"Source: {item['source']}\n{item['content']}"
        )

    return "\n\n---\n\n".join(parts)
