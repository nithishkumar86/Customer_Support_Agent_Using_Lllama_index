# 🤖 Customer Support Agent — LlamaIndex

An AI-powered customer support agent for ShopEasy e-commerce that handles complex multi-tool queries using ReAct Agent.

---

## 💡 What Makes This Different?

Unlike a simple RAG chatbot, this **ReAct Agent THINKS, DECIDES which tool to use, and COMBINES multiple answers** into one complete response.

**Example:**
> *"My order #1234 is delayed, what is the refund policy and calculate refund for Rs.2500 with 10% fee?"*

Agent automatically:
- Checks order status from PostgreSQL ✅
- Searches refund policy via RAG ✅
- Calculates refund amount ✅

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Agent Framework | LlamaIndex ReAct Agent |
| Vector Store | Pinecone (Hybrid Search) |
| Document Store | PostgreSQL |
| Order Database | PostgreSQL |
| LLM | Groq (LLaMA 3.3 70B) |
| Embeddings | HuggingFace BAAI/bge-small-en-v1.5 |
| Backend | FastAPI |
| Frontend | Streamlit |
| Evaluation | Faithfulness + Relevancy |

---

## 🔧 7 Agent Tools

| Tool | Type | Purpose |
|---|---|---|
| Refund Policy Tool | QueryEngineTool | RAG + metadata filter |
| Shipping Policy Tool | QueryEngineTool | RAG + metadata filter |
| Return Policy Tool | QueryEngineTool | RAG + metadata filter |
| Payment Policy Tool | QueryEngineTool | RAG + metadata filter |
| Warranty Policy Tool | QueryEngineTool | RAG + metadata filter |
| Order Lookup Tool | FunctionTool | PostgreSQL queries |
| Calculator Tool | FunctionTool | Refund calculation |

---

## 📊 Results

```
Faithfulness Score : 1.0 ✅
Relevancy Score    : 1.0 ✅
Multi-tool queries : Working perfectly ✅
```

---

## 🏗️ Project Structure

```
Customer_Support_Agent/
│
├── Data/                          ← policy documents
│   ├── refund_policy.txt
│   ├── shipping_policy.txt
│   ├── return_policy.txt
│   ├── payment_policy.txt
│   └── warranty_policy.txt
│
├── src/
│   ├── backend/
│   │   ├── config.py              ← LLM + embedding settings
│   │   ├── vector_store.py        ← Pinecone setup
│   │   ├── agent.py               ← ReAct agent + tools
│   │   └── evaluator.py           ← RAG evaluation
│   │
│   ├── vector_store_tools/
│   │   └── policy_tool.py         ← base policy tool + calculator
│   │
│   └── order_status_db_tool/
│       └── order_status_tool.py   ← PostgreSQL order lookup
│
├── frontend/
│   └── app.py                     ← Streamlit UI
│
├── api.py                         ← FastAPI endpoints
├── requirements.txt
└── .env.example
```

---

## ⚙️ Setup

```bash
# 1. Clone repo
git clone https://github.com/nithishkumar86/Customer_Support_Agent_Using_Lllama_index
cd Customer_Support_Agent_Using_Lllama_index

# 2. Create virtual environment
uv venv
.venv\Scripts\activate

# 3. Install dependencies
uv add -r requirements.txt

# 4. Create .env file
GROQ_API_KEY=your_groq_key
PINECONE_API_KEY=your_pinecone_key
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=your_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password

# 5. Run FastAPI
uvicorn api:app --reload --port 8000

# 6. Run Streamlit
streamlit run app.py
```

---

## 🎯 Sample Queries

```
Simple:
→ What payment methods does ShopEasy accept?
→ How many days do I have to return a product?

Multi-tool:
→ My order #1234 is delayed, what is refund policy and calculate refund for Rs.2500 with 10% fee?
→ I bought shoes used 3 days doesn't suit me, what is return policy and refund for Rs.4500?
→ My product has manufacturing defect, what are my warranty options?
```

---

## 👨‍💻 Author

**M. NITHISHKUMAR**
B.Tech Student | Aspiring Junior AI Engineer

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue)](www.linkedin.com/in/nithishkumar-m-a89446300)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-black)](https://github.com/nithishkumar86)

---

## 📄 License

MIT License
