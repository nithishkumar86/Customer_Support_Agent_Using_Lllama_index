# frontend/app.py
import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="ShopEasy Support",
    page_icon="🛒",
    layout="centered"
)

st.title("🛒 ShopEasy Customer Support")
st.caption("Powered by ReAct Agent + RAG")
st.divider()

# ─────────────────────────────────────────
# Check API health
# ─────────────────────────────────────────
def check_api():
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

if not check_api():
    st.error("❌ API not running! Start FastAPI first.")
    st.code("uvicorn api:app --reload --port 8000")
    st.stop()
else:
    st.success("✅ Agent is ready!")

st.divider()

# ─────────────────────────────────────────
# Chat History
# ─────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and "metadata" in message:
            meta = message["metadata"]
            col1, col2, col3 = st.columns(3)
            col1.metric("Faithfulness", meta["faithfulness"])
            col2.metric("Relevancy",    meta["relevancy"])
            col3.metric("Attempts",     meta["attempts"])

# ─────────────────────────────────────────
# Query Input
# ─────────────────────────────────────────
query = st.chat_input("Ask anything about your order or our policies...")

if query:
    with st.chat_message("user"):
        st.markdown(query)
    st.session_state.messages.append({
        "role"    : "user",
        "content" : query
    })

    with st.chat_message("assistant"):
        with st.spinner("🤖 Agent is thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/query",
                    json={"query": query},
                    timeout=120
                )

                if response.status_code == 200:
                    data = response.json()

                    st.markdown(data["answer"])

                    st.divider()
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Faithfulness", data["faithfulness"])
                    col2.metric("Relevancy",    data["relevancy"])
                    col3.metric("Attempts",     data["attempts"])

                    if data["status"] == "passed":
                        st.success("✅ Evaluation passed!")
                    elif data["status"] == "retried":
                        st.warning("⚠️ Answer refined after retry!")
                    else:
                        st.error("❌ Max retries reached!")

                    st.session_state.messages.append({
                        "role"     : "assistant",
                        "content"  : data["answer"],
                        "metadata" : {
                            "faithfulness" : data["faithfulness"],
                            "relevancy"    : data["relevancy"],
                            "attempts"     : data["attempts"]
                        }
                    })
                else:
                    st.error(f"❌ API Error: {response.status_code}")

            except requests.exceptions.Timeout:
                st.error("⏱️ Request timed out! Agent is taking too long.")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# ─────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()