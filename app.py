
import streamlit as st

# --------------------------------------------------
# MuralGuard AI - Main Application
# BITS Pilani WILP - Conversational AI
# Group 41 - Assignment 1, Phase I
# --------------------------------------------------

st.set_page_config(
    page_title="MuralGuard AI",
    page_icon="🎨",
    layout="wide"
)

# Application header
st.title("🎨 MuralGuard AI")

st.subheader(
    "Public-Mural Conservation and "
    "Materials-Approval Coordinator"
)

st.info(
    "Phase I prototype: This application uses synthetic "
    "records and provides decision support. It does not "
    "certify conservation materials or replace specialist approval."
)

# Welcome section
st.markdown("### Welcome to MuralGuard AI")

st.write(
    "MuralGuard AI helps conservation teams manage mural records, "
    "proposed treatments, material compatibility checks and "
    "mandatory approval evidence."
)

# Application modules
st.markdown("### Available Functions")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 🏛️ Mural Management")
    st.write(
        "Register murals and retrieve their recorded condition."
    )

    st.markdown("#### 🧪 Material Compatibility")
    st.write(
        "Check documented compatibility between mural surfaces "
        "and proposed treatment materials."
    )

with col2:
    st.markdown("#### 📋 Approval Management")
    st.write(
        "Track required evidence and approval status."
    )

    st.markdown("#### ✅ Treatment Eligibility")
    st.write(
        "Identify missing prerequisites before a treatment can proceed."
    )

st.divider()

# Initial conversational interface
st.markdown("### Chat with MuralGuard AI")

user_input = st.chat_input(
    "Ask MuralGuard AI a question..."
)

if user_input:

    st.chat_message("user").write(user_input)

    st.chat_message("assistant").write(
        "The conversational engine is not connected yet. "
        "It will be implemented in the next development stage."
    )

# Footer
st.divider()

st.caption(
    "MuralGuard AI | BITS Pilani WILP | Group 41 | Phase I"
)