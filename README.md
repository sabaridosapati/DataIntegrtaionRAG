# Partner Data Integration RAG

A retrieval-augmented generation (RAG) demo for a data integration application. It pulls
partner records from a SQL source, turns them into narrative text, embeds and stores them
in a vector DB, and answers natural-language questions about partners through a Streamlit UI.

## Architecture

```
SQL source (SQLite)  --extract-->  Jinja2 template  --render-->  NLP text
                                                                      |
                                                                   chunk
                                                                      |
                                                            Gemini embeddings
                                                                      |
                                                                      v
                                                                  ChromaDB
                                                                      |
                                            user question --embed--> query (top-k)
                                                                      |
                                                        retrieved chunks + question
                                                                      |
                                                                Gemini (generate)
                                                                      |
                                                                      v
                                                              Streamlit answer UI
```

| Stage | File | Notes |
|---|---|---|
| 1. Extract | `src/db.py` | Dummy "Oracle/SQL" source backed by SQLite, seeded with 4 partners. Swap `get_connection()` for a real Oracle/SQL Server driver later; `EXTRACT_PARTNERS_SQL` stays the same shape. |
| 2. Structured -> NLP | `src/templates/partner_profile.j2`, `src/nlp_convert.py` | Jinja2 template renders each SQL row into a narrative paragraph. |
| 3. Chunk | `src/chunking.py` | Character-based chunking with overlap. |
| 4. Embed | `src/embeddings.py` | Gemini embeddings (`gemini-embedding-001`) via the `google-genai` SDK. |
| 4. Load | `src/vector_store.py` | ChromaDB, persisted locally under `data/chroma/`. |
| Orchestration | `src/build_index.py` | Runs steps 1-4 end to end. |
| 5. Retrieve + Generate | `src/rag.py` | Embeds the question, retrieves top-k chunks, tags each with its partner name, asks Gemini (`gemini-2.5-flash`) to answer from that context only. |
| UI | `app.py` | Streamlit: rebuild-index button, source data table, question box, answer with expandable sources. |

## Setup

1. **Activate the venv** (already created at `RAGUI/`):
   ```
   RAGUI\Scripts\activate
   ```
2. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```
3. **Configure your API key:** copy `.env.example` to `.env` and fill in `GEMINI_API_KEY`
   (get one from [Google AI Studio](https://aistudio.google.com/apikey)). Never put real
   secrets in `.env.example` — that file is the template, `.env` is the one that's gitignored.

   If you're behind SSL-inspecting security software (e.g. Avast, a corporate proxy) and see
   `CERTIFICATE_VERIFY_FAILED` errors, export that software's root certificate, append it to a
   copy of `certifi`'s CA bundle, and point `SSL_CERT_FILE` / `REQUESTS_CA_BUNDLE` /
   `GRPC_DEFAULT_SSL_ROOTS_FILE_PATH` at the combined file in `.env` (see the commented-out
   example lines in `.env.example`).

## Usage

**Build/rebuild the vector index** (extract -> template -> chunk -> embed -> load):
```
RAGUI\Scripts\python.exe src\build_index.py
```

**Launch the UI:**
```
RAGUI\Scripts\python.exe -m streamlit run app.py
```
Then open http://localhost:8501, click **Rebuild index** in the sidebar (first run only),
and ask questions like:
- "Which partner is having integration issues right now, and why?"
- "What integration technology and data format does the retail partner use?"
- "Which partners use batch or message-queue based integration?"

## Project structure

```
DataRAG/
├── app.py                       Streamlit UI
├── requirements.txt
├── .env / .env.example          Secrets / template (Gemini key, model names, optional CA bundle paths)
├── data/                        Generated at runtime: partners.db, chroma/, combined_ca_bundle.pem (gitignored)
├── RAGUI/                       Python 3.11 venv (gitignored)
└── src/
    ├── db.py                    Dummy SQL source + extraction query
    ├── templates/
    │   └── partner_profile.j2   Structured-data -> NLP template
    ├── nlp_convert.py           Renders rows through the template
    ├── chunking.py              Text chunker
    ├── embeddings.py            Gemini embeddings wrapper
    ├── vector_store.py          ChromaDB wrapper
    ├── build_index.py           Orchestrates extract -> template -> chunk -> embed -> load
    └── rag.py                   Retrieval + Gemini answer generation
```

## Customizing

- **Real source DB:** replace `get_connection()` in `src/db.py` with your Oracle
  (`oracledb`) or SQL Server (`pyodbc`) connection; keep `EXTRACT_PARTNERS_SQL` returning the
  same columns, or update the Jinja2 template to match new fields.
- **Different vector DB:** swap `src/vector_store.py` for a Pinecone/FAISS/etc. client; the
  rest of the pipeline only depends on `upsert_chunks()` and `query()`.
- **Different embedding/chat models:** change `GEMINI_EMBED_MODEL` / `GEMINI_CHAT_MODEL` in
  `.env`.
