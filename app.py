import streamlit as st
from html import escape
from agent.llm_groq import get_intent
from agent.router import route_request

st.set_page_config(page_title="Stock AI Agent", layout="centered")

st.markdown(
    """
    <style>
    .main .block-container {
        padding-top: 1.2rem;
        padding-bottom: 5.8rem;
        max-width: 820px;
    }
    .chat-row {
        margin: 0.35rem 0;
    }
    .chat-row.user {
        text-align: right;
    }
    .chat-row.agent {
        text-align: left;
    }
    .chat-label {
        font-size: 0.78rem;
        color: #9ca3af;
        margin-bottom: 0.2rem;
    }
    .chat-bubble {
        display: inline-block;
        width: fit-content;
        max-width: 80%;
        padding: 0.58rem 0.75rem;
        border-radius: 12px;
        line-height: 1.45;
        white-space: pre-wrap;
        word-break: break-word;
        text-align: left;
    }
    .chat-bubble.user {
        background: #3C4142;
        color: #ffffff;
    }
    .chat-text.agent {
        display: block;
        max-width: 100%;
        line-height: 1.45;
        white-space: pre-wrap;
        word-break: break-word;
        text-align: left;
        color: inherit;
    }
    h1 {
        letter-spacing: 0.2px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- TITLE ----------------
st.markdown(
    "<h1 style='text-align:center;'> Stock AI Agent</h1>",
    unsafe_allow_html=True
)

# ---------------- SESSION STATE ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- CHAT HISTORY DISPLAY ----------------
for i, msg in enumerate(st.session_state.messages):
    role = msg["role"]
    is_user = role == "user"
    row_class = "user" if is_user else "agent"
    label = "User" if is_user else "Agent"
    safe_content = escape(msg["content"]).replace("\n", "<br>")
    content_class = "chat-bubble user" if is_user else "chat-text agent"

    st.markdown(
        f"""
        <div class="chat-row {row_class}">
            <div class="chat-label">{label}</div>
            <div class="{content_class}">{safe_content}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Show raw JSON only for assistant messages.
    if role == "assistant" and "raw" in msg:
        with st.expander(f"View raw JSON ({i + 1})"):
            st.json(msg["raw"])

# Streamlit keeps chat_input pinned near the bottom of the viewport.
query = st.chat_input("Ask about a stock...")

# ---------------- PROCESS QUERY ----------------
if query:

    # store user message
    st.session_state.messages.append({
        "role": "user",
        "content": query
    })

    with st.spinner("Thinking..."):

        # Step 1: intent detection
        intent_data = get_intent(query)

        # Step 2: tool execution (returns {json, text})
        response = route_request(intent_data)

        # safety fallback
        if not isinstance(response, dict):
            response = {
                "json": {},
                "text": str(response)
            }

    # store assistant message
    st.session_state.messages.append({
        "role": "assistant",
        "content": response["text"],
        "raw": response["json"]
    })

    st.rerun()