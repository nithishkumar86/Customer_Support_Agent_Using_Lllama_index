# api.py

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from src.backend.agent import get_agent, run_agent_with_evaluation

load_dotenv()

# ─────────────────────────────────────────
# Global Agent
# ─────────────────────────────────────────
agent = None


# ─────────────────────────────────────────
# Lifespan
# ─────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global agent
    print("🚀 Starting up — loading agent...")
    agent = get_agent()
    print("✅ Agent ready!")
    yield
    print("👋 Shutting down...")


# ─────────────────────────────────────────
# FastAPI App
# ─────────────────────────────────────────
app = FastAPI(
    title="ShopEasy Customer Support Agent",
    description="AI powered customer support using ReAct Agent + RAG",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# ─────────────────────────────────────────
# Request Model
# ─────────────────────────────────────────
class QueryRequest(BaseModel):
    query: str


# ─────────────────────────────────────────
# Endpoints
# ─────────────────────────────────────────

@app.get("/health")
def health_check():
    return {
        "status"  : "healthy",
        "message" : "ShopEasy Customer Support Agent is running!"
    }


@app.post("/query")
async def query_endpoint(request: QueryRequest):
    global agent
    try:
        if agent is None:
            raise HTTPException(
                status_code=503,
                detail="Agent not loaded yet!"
            )
        result = await run_agent_with_evaluation(
            agent=agent,
            query=request.query
        )
        return {
            "query"        : request.query,
            "answer"       : result["answer"],
            "faithfulness" : result["faithfulness"],
            "relevancy"    : result["relevancy"],
            "status"       : result["status"],
            "attempts"     : result["attempts"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))