"""Orchestrates the full pipeline: SQL extract -> NLP template -> chunk -> embed -> load into Chroma."""
from db import init_db, extract_partners
from nlp_convert import rows_to_documents
from chunking import chunk_documents
from embeddings import embed_documents
from vector_store import reset_collection, upsert_chunks


def build_index(chunk_size: int = 400, overlap: int = 50) -> int:
    init_db()
    rows = extract_partners()
    documents = rows_to_documents(rows)
    chunks = chunk_documents(documents, chunk_size=chunk_size, overlap=overlap)

    embeddings = embed_documents([c["text"] for c in chunks])

    collection = reset_collection()
    upsert_chunks(collection, chunks, embeddings)
    return len(chunks)


if __name__ == "__main__":
    n = build_index()
    print(f"Indexed {n} chunks from {len(extract_partners())} partners into ChromaDB.")
