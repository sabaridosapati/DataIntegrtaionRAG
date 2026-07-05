"""ChromaDB wrapper. Embeddings are computed externally (via Gemini) and
passed in directly, so Chroma is used purely as storage + similarity search."""
from pathlib import Path
import chromadb

PERSIST_DIR = Path(__file__).resolve().parent.parent / "data" / "chroma"
COLLECTION_NAME = "partners"


def get_collection():
    client = chromadb.PersistentClient(path=str(PERSIST_DIR))
    return client.get_or_create_collection(
        name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )


def reset_collection():
    client = chromadb.PersistentClient(path=str(PERSIST_DIR))
    client.delete_collection(COLLECTION_NAME) if COLLECTION_NAME in [
        c.name for c in client.list_collections()
    ] else None
    return client.get_or_create_collection(
        name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )


def upsert_chunks(collection, chunks: list[dict], embeddings: list[list[float]]):
    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[c["metadata"] for c in chunks],
        embeddings=embeddings,
    )


def query(collection, query_embedding: list[float], top_k: int = 3):
    return collection.query(query_embeddings=[query_embedding], n_results=top_k)
