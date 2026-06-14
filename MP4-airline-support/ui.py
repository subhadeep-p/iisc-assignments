"""
ui.py — Streamlit frontend for the AI-Powered Airline Customer Support API.

Run inside the GitHub Codespace (after the FastAPI backend is up):

    streamlit run ui.py --server.port 8501 --server.address 0.0.0.0

It POSTs to the FastAPI backend (default http://localhost:8000/query). Override
with the AIRLINE_API_URL environment variable if needed.
"""
import os
import requests
import streamlit as st

API_URL = os.environ.get("AIRLINE_API_URL", "http://localhost:8000/query")

st.set_page_config(page_title="Airline Customer Support", page_icon="✈️", layout="centered")

st.title("✈️ AI-Powered Airline Customer Support")
st.caption("Ask about flight status, schedules, baggage rules, refunds, special assistance, and more.")

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.subheader("Example queries")
    examples = [
        "What is the status of flight 6E477 on 10 Nov 2026?",
        "Are there any flights from Delhi to Nagpur on 11 Nov 2026?",
        "How much free baggage is allowed for domestic flights?",
        "Can I carry a power bank in cabin baggage?",
        "What is the airline's cancellation policy?",
        "How do I request wheelchair assistance?",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True):
            st.session_state.pending = ex

# Render past messages
for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and msg.get("category"):
            st.caption(f"Category: {msg['category']}")
        st.markdown(msg["content"])

prompt = st.chat_input("Ask a question about your flight or our policies")
if not prompt and st.session_state.get("pending"):
    prompt = st.session_state.pop("pending")

if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                resp = requests.post(API_URL, json={"query": prompt}, timeout=120)
                resp.raise_for_status()
                data = resp.json()
                answer   = data.get("response", "(no response)")
                category = data.get("category", "Unknown")
                st.caption(f"Category: {category}")
                st.markdown(answer)
                st.session_state.history.append({
                    "role": "assistant", "content": answer, "category": category,
                })
            except Exception as e:
                err = f"Error contacting backend: {e}"
                st.error(err)
                st.session_state.history.append({"role": "assistant", "content": err})
