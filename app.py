import uuid

import streamlit as st

from src.conversation_manager import (
    get_chat_history,
    handle_message,
    new_conversation_state,
)
from src.database import initialize_database
from src.seed_data import seed_murals

st.set_page_config(page_title="MuralGuard AI", page_icon="🎨", layout="wide")

# Safe to call repeatedly: table creation and sample inserts are idempotent.
initialize_database()
seed_murals()

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "conversation_state" not in st.session_state:
    st.session_state.conversation_state = new_conversation_state()

st.title("🎨 MuralGuard AI")
st.subheader("Public-Mural Conservation and Materials-Approval Coordinator")
st.info(
    "Phase I prototype using synthetic records. MuralGuard AI provides workflow decision support; "
    "it does not certify materials, replace conservation specialists or authorize physical restoration."
)

with st.sidebar:
    st.markdown("### Available functions")
    st.markdown(
        "- Retrieve and register mural records\n"
        "- Check documented material compatibility\n"
        "- Create treatment proposals\n"
        "- Review approval records\n"
        "- Evaluate treatment prerequisites"
    )
    st.markdown("---")
    if st.button("Start a new conversation", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.conversation_state = new_conversation_state()
        st.rerun()
    st.caption("Data is stored in the local SQLite project database.")

st.markdown("### Chat with MuralGuard AI")
st.caption("Try: `list murals`, `show M-101`, `check compatibility for M-101 using limewash`, or `help`.")

history = get_chat_history(st.session_state.session_id)
for item in history:
    with st.chat_message(item["role"]):
        st.markdown(item["message"])

prompt = st.chat_input("Ask MuralGuard AI a question...")
if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)
    answer, updated_state = handle_message(
        prompt,
        st.session_state.conversation_state,
        st.session_state.session_id,
    )
    st.session_state.conversation_state = updated_state
    with st.chat_message("assistant"):
        st.markdown(answer)

st.divider()
st.caption("MuralGuard AI | BITS Pilani WILP | Conversational AI | Assignment 1 – Phase I | Group 41")
