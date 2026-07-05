import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from db import init_db, extract_partners  # noqa: E402
from nlp_convert import rows_to_documents  # noqa: E402
from build_index import build_index  # noqa: E402
from rag import answer  # noqa: E402

st.set_page_config(page_title="SFG Partner RAG", page_icon="🔎", layout="wide")
st.title("Partner Data Integration RAG")
st.caption("SQL → Jinja2 NLP template → chunk → Gemini embeddings → ChromaDB → Gemini answer")

init_db()

with st.sidebar:
    st.header("Index")
    st.write("Rebuild the vector index from the source SQL table whenever the underlying data changes.")
    if st.button("Rebuild index", type="primary"):
        try:
            with st.spinner("Extracting, templating, chunking, embedding..."):
                n_chunks = build_index()
            st.success(f"Indexed {n_chunks} chunks.")
        except Exception as e:
            st.error(f"Failed to build index: {e}")

    top_k = st.slider("Chunks to retrieve (top_k)", min_value=1, max_value=4, value=3)

    st.divider()
    st.header("Source data (4 partners)")
    st.dataframe(pd.DataFrame(extract_partners()), use_container_width=True, hide_index=True)

st.subheader("Ask a question about your partners")
question = st.text_input(
    "e.g. Which partner has integration issues right now?",
    key="question",
)

if st.button("Ask") and question.strip():
    try:
        with st.spinner("Retrieving context and generating answer..."):
            result = answer(question, top_k=top_k)
        st.markdown("### Answer")
        st.write(result["answer"])

        with st.expander("Retrieved context (sources)"):
            for hit in result["sources"]:
                meta = hit["metadata"]
                st.markdown(f"**{meta.get('partner_name', 'Unknown')}** — distance: {hit['distance']:.4f}")
                st.write(hit["text"])
                st.markdown("---")
    except Exception as e:
        st.error(
            f"Failed to answer: {e}\n\n"
            "Make sure the index has been built and GEMINI_API_KEY is set in your .env file."
        )

with st.expander("Preview: generated NLP documents (before chunking/embedding)"):
    for doc in rows_to_documents(extract_partners()):
        st.write(doc["text"])
        st.markdown("---")
