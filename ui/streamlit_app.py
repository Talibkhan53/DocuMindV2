import os
from typing import Any

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8001")
TIMEOUT = 180  # a local LLM can be slow

st.set_page_config(page_title="DocuMind", page_icon="📄")
st.title("📄 DocuMind")


def call_api(method, path, **kwargs) -> tuple[Any, str | None]:
    """Call the DocuMind API. Returns (data, error_message)."""
    try:
        r = httpx.request(method, f"{API_URL}{path}", timeout=TIMEOUT, **kwargs)
    except httpx.HTTPError as exc:
        return None, f"Cannot reach the API: {exc}"
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        return None, f"{r.status_code}: {detail}"
    return r.json(), None


# ---------- sidebar: upload + pick a document ----------
with st.sidebar:
    st.header("Documents")
    uploaded = st.file_uploader("Upload a .txt or .csv file", type=["txt", "csv"])
    if uploaded and st.button("Index document"):
        with st.spinner("Indexing..."):
            data, err = call_api(
                "POST", "/documents", files={"file": (uploaded.name, uploaded.getvalue())}
            )
        if err:
            st.error(err)
        else:
            st.success(f"{data['file_name']}: {data['status']} ({data['chunks']} chunks)")

    docs, err = call_api("GET", "/documents")
    if err:
        st.error(err)
        docs = []

    names = {d["document_id"]: d["file_name"] for d in docs}
    doc_id = (
        st.selectbox("Chat with", options=list(names), format_func=lambda i: names[i])
        if names
        else None
    )

if not doc_id:
    st.info("Upload a document in the sidebar to get started.")
    st.stop()

# chat history is kept per document
history = st.session_state.setdefault(f"history_{doc_id}", [])

# ---------- actions ----------
if st.button("Summarize document"):
    with st.spinner("Summarizing..."):
        data, err = call_api("POST", f"/documents/{doc_id}/summarize")
    history.append(
        {
            "role": "assistant",
            "content": f"⚠️ {err}" if err else "**Summary**\n\n" + data["summary"],
        }
    )

question = st.chat_input("Ask something about this document")
if question:
    history.append({"role": "user", "content": question})
    with st.spinner("Thinking..."):
        data, err = call_api("POST", f"/documents/{doc_id}/chat", json={"question": question})
    if err:
        history.append({"role": "assistant", "content": f"⚠️ {err}"})
    else:
        history.append(
            {"role": "assistant", "content": data["answer"], "sources": data["sources"]}
        )

# ---------- show the conversation ----------
for msg in history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Sources"):
                for s in msg["sources"]:
                    st.write(
                        f"{s['file_name']} · part {s['chunk_index'] + 1} · score {s['score']:.2f}"
                    )