"""Simple character-based chunker with overlap.

Each partner profile is short, so most will end up as a single chunk;
this exists so longer documents (or richer partner notes) split cleanly.
"""


def chunk_text(text: str, chunk_size: int = 400, overlap: int = 50) -> list[str]:
    text = text.strip()
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end].strip())
        start = end - overlap
    return [c for c in chunks if c]


def chunk_documents(documents: list[dict], chunk_size: int = 400, overlap: int = 50) -> list[dict]:
    """Takes [{"id", "text", "metadata"}, ...] -> flat list of chunk dicts
    with a unique chunk id ('<doc-id>::<n>') and the parent metadata attached."""
    chunks = []
    for doc in documents:
        pieces = chunk_text(doc["text"], chunk_size=chunk_size, overlap=overlap)
        for i, piece in enumerate(pieces):
            chunks.append({
                "id": f"{doc['id']}::{i}",
                "text": piece,
                "metadata": doc["metadata"],
            })
    return chunks
