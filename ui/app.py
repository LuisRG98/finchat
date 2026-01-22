import streamlit as st
import requests

API_URL = "http://localhost:8000/agent/ask"

st.set_page_config(page_title="FinChat Agent", layout="centered")

st.title("💰 FinChat – Financial Intelligent Agent")

st.markdown(
    """
    Ask questions about your spending, alerts, and financial behavior.
    The agent has **memory** and improves answers over time.
    """
)

question = st.text_input("Ask a financial question:")

if st.button("Ask Agent"):
    if not question:
        st.warning("Please enter a question.")
    else:
        response = requests.post(
            API_URL,
            json={"question": question}
        )

        if response.status_code == 200:
            data = response.json()

            st.subheader("📊 Answer")
            st.success(data["answer"])

            if data["memory_hits"]:
                st.subheader("🧠 Agent Memory")
                for item in data["memory_hits"]:
                    st.json(item)
        else:
            st.error("Error communicating with the agent.")
