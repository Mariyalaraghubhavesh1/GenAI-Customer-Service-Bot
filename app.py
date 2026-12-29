import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from src.knowledge_base import KnowledgeBase
from src.llm import generate_answer

load_dotenv()
st.set_page_config(page_title="GenAI Customer Service Bot", page_icon="🤖")
st.title("🤖 GenAI Customer Service Bot")
st.caption("Ask questions about the sample FAQ or upload your own business documents.")
SAMPLE = Path("data/sample_faq.md")


@st.cache_data
def read_sample():
    return SAMPLE.read_bytes() if SAMPLE.exists() else b""


if "chunks" not in st.session_state:
    base = KnowledgeBase()
    if read_sample():
        base.add_document("sample_faq.md", read_sample())
    st.session_state.chunks = base.chunks
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Knowledge base")
    files = st.file_uploader("Upload PDF, TXT or Markdown", type=["pdf", "txt", "md"], accept_multiple_files=True)
    if st.button("Index uploaded documents"):
        kb = KnowledgeBase(st.session_state.chunks)
        count = 0
        for file in files or []:
            try:
                count += kb.add_document(file.name, file.getvalue())
            except Exception as exc:
                st.error(f"{file.name}: {exc}")
        st.session_state.chunks = kb.chunks
        st.success(f"Added {count} text chunk(s).")
    if os.getenv("OPENAI_API_KEY", "").strip():
        st.success("OpenAI generation enabled")
    else:
        st.info("Retrieval-only mode: add OPENAI_API_KEY to enable generated answers.")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("How can we help?")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    matches = KnowledgeBase(st.session_state.chunks).retrieve(question, 3)
    with st.chat_message("assistant"):
        if not matches:
            answer = "I couldn't find that information in the available documents. Please contact the business support team."
            st.markdown(answer)
        else:
            context = "\n\n".join(f"[{c.source}] {c.text}" for c, _ in matches)
            try:
                answer = generate_answer(question, context)
            except RuntimeError:
                answer = "I found these relevant passages. Add an OpenAI API key to enable generated answers.\n\n" + "\n\n".join(f"> {c.text}" for c, _ in matches)
            except Exception:
                answer = "The answer service is temporarily unavailable. Here are the retrieved passages:\n\n" + "\n\n".join(f"> {c.text}" for c, _ in matches)
            st.markdown(answer)
            with st.expander("Retrieved sources"):
                for c, score in matches:
                    st.caption(f"{c.source} · relevance {score:.3f}")
                    st.write(c.text)
        st.session_state.messages.append({"role": "assistant", "content": answer})
