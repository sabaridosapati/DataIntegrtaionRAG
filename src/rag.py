"""Retrieval-augmented generation: embed query -> retrieve chunks from Chroma -> answer with Gemini."""
import os
from google.genai import types
from dotenv import load_dotenv

from embeddings import embed_query, _get_client
from vector_store import get_collection, query as query_collection

load_dotenv()

CHAT_MODEL = os.environ.get("GEMINI_CHAT_MODEL", "gemini-2.5-flash")

SYSTEM_PROMPT = """You are an assistant for a data integration platform's partner directory.
Answer the user's question using ONLY the partner context provided below.
If the context does not contain the answer, say you don't have that information.
Be concise and cite partner names when relevant."""


def retrieve(question: str, top_k: int = 3):
    collection = get_collection()
    q_embedding = embed_query(question)
    results = query_collection(collection, q_embedding, top_k=top_k)

    hits = []
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    for doc, meta, dist in zip(docs, metas, distances):
        hits.append({"text": doc, "metadata": meta, "distance": dist})
    return hits


def answer(question: str, top_k: int = 3) -> dict:
    hits = retrieve(question, top_k=top_k)
    context = "\n\n".join(
        f"- [Partner: {h['metadata'].get('partner_name', 'Unknown')}] {h['text']}" for h in hits
    )

    client = _get_client()
    prompt = f"Context:\n{context}\n\nQuestion: {question}"
    response = client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )

    return {"answer": response.text, "sources": hits}
