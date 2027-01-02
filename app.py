import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from src.knowledge_base import KnowledgeBase
from src.llm import generate_answer
from src.sentiment import analyze_sentiment
from src.escalation import evaluate_escalation, create_escalation_record

load_dotenv()
st.set_page_config(page_title="Northstar | AI Support", page_icon="✦", layout="wide")
st.markdown("""
<style>
.stApp {background: radial-gradient(circle at 10% 0%, #172b50 0, #0b1426 42%, #080e1b 100%); color:#edf4ff;}
.block-container {max-width: 1080px; padding-top: 2rem; padding-bottom: 3rem;}
.hero {padding: 1.5rem 1.7rem; border:1px solid #29456c; border-radius:22px; background:linear-gradient(120deg,rgba(25,57,96,.85),rgba(12,27,48,.8)); margin-bottom:1.2rem;}
.hero h1 {font-size:2.2rem; margin:0; color:#f4f8ff;}
.hero p {color:#b9cbe2; margin:.45rem 0 0 0;}
div[data-testid="stChatMessage"] {border:1px solid rgba(120,160,210,.18); border-radius:16px; background:rgba(18,32,54,.62); padding:.8rem 1rem;}
div[data-testid="stSidebar"] {background:#0d192b;}
.stButton>button {border-radius:12px; border:1px solid #31547d; background:#142a46; color:#eaf4ff;}
</style>
""", unsafe_allow_html=True)

SAMPLE = Path("data/sample_faq.md")


@st.cache_data
def read_sample():
    return SAMPLE.read_bytes() if SAMPLE.exists() else b""


def make_initial_chunks():
    base = KnowledgeBase()
    if read_sample():
        base.add_document("sample_faq.md", read_sample())
    return base.chunks


if "chunks" not in st.session_state:
    st.session_state.chunks = make_initial_chunks()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None
if "negative_started_at" not in st.session_state:
    st.session_state.negative_started_at = None
if "negative_conversation_summary" not in st.session_state:
    st.session_state.negative_conversation_summary = ""
if "escalation_records" not in st.session_state:
    st.session_state.escalation_records = []
if "last_timeout_escalated_at" not in st.session_state:
    st.session_state.last_timeout_escalated_at = None

st.markdown("""
<div class="hero">
  <h1>✦ Northstar AI Support</h1>
  <p>Your intelligent customer-service assistant · Answers grounded in your business knowledge</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## Knowledge center")
    st.caption("Add approved business documents to extend the assistant's knowledge.")
    uploads = st.file_uploader("Upload PDF, TXT or Markdown", type=["pdf", "txt", "md", "markdown"], accept_multiple_files=True)
    if st.button("Index documents", use_container_width=True):
        kb = KnowledgeBase(st.session_state.chunks)
        total = 0
        for file in uploads or []:
            try:
                total += kb.add_document(file.name, file.getvalue())
            except Exception as exc:
                st.error(f"Could not read {file.name}: {exc}")
        st.session_state.chunks = kb.chunks
        st.success(f"Indexed {total} text chunk(s).")
    st.divider()
    st.markdown("### Runtime")
    if os.getenv("OPENAI_API_KEY", "").strip():
        st.success("LLM mode configured")
    else:
        st.info("Retrieval-only demo mode")
    st.caption(f"Knowledge chunks: {len(st.session_state.chunks)}")
    st.markdown("### Escalation activity")
    st.caption(f"Recorded escalations this session: {len(st.session_state.escalation_records)}")
    for record in st.session_state.escalation_records[-5:]:
        st.warning(f"{record['reason']} → {record['queue']}")
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if not st.session_state.messages:
    st.markdown("### Welcome! How can I help today?")
    st.caption("Try one of these example questions to explore the sample support knowledge base.")
    cols = st.columns(3)
    examples = [
        "How long does delivery take?",
        "What is the return policy?",
        "How does the warranty work?",
    ]
    for col, prompt in zip(cols, examples):
        with col:
            if st.button(prompt, use_container_width=True):
                st.session_state.pending_question = prompt
                st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Ask about orders, returns, refunds or warranty…")
if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = None

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    recent_user_messages = [m["content"] for m in st.session_state.messages if m["role"] == "user"][-6:]
    sentiment = analyze_sentiment(question, recent_user_messages[:-1])
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    if sentiment.label in {"negative", "frustrated", "sarcastic"}:
        if st.session_state.negative_started_at is None:
            st.session_state.negative_started_at = now
        st.session_state.negative_conversation_summary = " | ".join(recent_user_messages)[-1000:]
    elif sentiment.label in {"positive", "neutral"}:
        st.session_state.negative_started_at = None
        st.session_state.negative_conversation_summary = ""
        st.session_state.last_timeout_escalated_at = None
    decision = evaluate_escalation(question, sentiment, st.session_state.negative_started_at, now)
    record = create_escalation_record(decision, " | ".join(recent_user_messages), now)
    if record:
        st.session_state.escalation_records.append(record)

    with st.chat_message("assistant", avatar="✦"):
        st.caption(f"Message analysis: **{sentiment.label}** · heuristic confidence {sentiment.confidence:.0%}")
        if decision.get("escalate"):
            st.error(f"Human escalation triggered: {decision['reason']} · Queue: {decision['queue']}")
        elif decision["queue"] == "next_business_day":
            st.info(f"Normal complaint scheduled for next working day: {decision['scheduled_for']}")
    matches = KnowledgeBase(st.session_state.chunks).retrieve(question, top_k=3)
    with st.chat_message("assistant", avatar="✦"):
        if not matches:
            answer = ("I couldn't find that information in the available documents. "
                      "Please contact the business support team for confirmation.")
            st.markdown(answer)
        else:
            context = "\\n\\n".join(f"[Source: {chunk.source}] {chunk.text}" for chunk, _ in matches)
            try:
                answer = generate_answer(question, context)
            except RuntimeError:
                answer = ("**Knowledge-base matches**\\n\\n"
                          "The app is in retrieval-only mode. Configure an OpenAI API key "
                          "to enable generated answers.\\n\\n"
                          + "\\n\\n".join(f"> {chunk.text}" for chunk, _ in matches))
            except Exception:
                answer = ("The AI answer service is temporarily unavailable. Here are the "
                          "relevant passages instead:\\n\\n"
                          + "\\n\\n".join(f"> {chunk.text}" for chunk, _ in matches))
            st.markdown(answer)
            with st.expander("View retrieved sources"):
                for chunk, score in matches:
                    st.caption(f"{chunk.source} · relevance score {score:.3f}")
                    st.write(chunk.text)
        st.session_state.messages.append({"role": "assistant", "content": answer})


# Lightweight in-session timer. It runs only while the Streamlit session is active;
# durable notifications require a database-backed worker in production.
@st.fragment(run_every="15s")
def check_negative_timeout():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    started = st.session_state.get("negative_started_at")
    if started is None or st.session_state.get("last_timeout_escalated_at") is not None:
        return
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    decision = evaluate_escalation(
        "still unresolved",
        analyze_sentiment("still waiting"),
        started,
        now,
    )
    if decision.get("escalate") and decision.get("condition") == "negative_timeout_15m":
        record = create_escalation_record(
            decision,
            st.session_state.get("negative_conversation_summary", ""),
            now,
        )
        st.session_state.escalation_records.append(record)
        st.session_state.last_timeout_escalated_at = now
        st.error("Automatic 15-minute escalation triggered: " + decision["reason"])

check_negative_timeout()
