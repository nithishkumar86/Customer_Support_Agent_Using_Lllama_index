# src/backend/agent.py

import os
import asyncio
from dotenv import load_dotenv
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    StorageContext,
    Settings
)
from pathlib import Path
from llama_index.core.tools import FunctionTool
from llama_index.core.agent.workflow import ReActAgent
from llama_index.core.workflow import Context
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.storage.docstore.postgres import PostgresDocumentStore
from src.backend.config import initialize_settings
from src.backend.vector_store import create_index_if_not_exists, check_index_has_vectors
from src.backend.evaluator import evaluate_response
from src.order_status_db_tool.order_status_tool import lookup_order
from src.vector_store_tools.policy_tool import get_policy_tool
from src.vector_store_tools.refund_calculator_tool import calculate_refund

load_dotenv()


# ─────────────────────────────────────────
# PostgreSQL URI
# ─────────────────────────────────────────
def get_postgres_uri():
    return (
        f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}"
        f"@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}"
        f"/{os.getenv('POSTGRES_DB')}"
    )


# ─────────────────────────────────────────
# Load Documents with metadata
# ─────────────────────────────────────────

def load_documents():
    data_path = Path(__file__).parent.parent / "Data"

    policy_files = {
        "refund_policy.txt"   : "refund",
        "shipping_policy.txt" : "shipping",
        "return_policy.txt"   : "return",
        "payment_policy.txt"  : "payment",
        "warranty_policy.txt" : "warranty"
    }

    all_documents = []
    for filename, policy_type in policy_files.items():
        filepath = os.path.join(data_path, filename)
        docs     = SimpleDirectoryReader(input_files=[filepath]).load_data()
        for doc in docs:
            doc.metadata["policy_type"] = policy_type
        all_documents.extend(docs)

    print(f"✅ Loaded {len(all_documents)} documents!")
    return all_documents


# ─────────────────────────────────────────
# Build or Load Index
# ─────────────────────────────────────────
def get_index():
    initialize_settings()

    pinecone_index = create_index_if_not_exists()
    vector_store   = PineconeVectorStore(pinecone_index=pinecone_index)
    docstore       = PostgresDocumentStore.from_uri(uri=get_postgres_uri())

    storage_context = StorageContext.from_defaults(
        vector_store=vector_store,
        docstore=docstore
    )

    if check_index_has_vectors():
        print("✅ Loading existing index...")
        index = VectorStoreIndex.from_vector_store(
            vector_store=vector_store,
            storage_context=storage_context
        )
    else:
        print("🔨 First run — Building index...")
        documents = load_documents()
        index     = VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context,
            show_progress=True
        )
        print("✅ Index built successfully!")

    return index


# ─────────────────────────────────────────
# Build ReAct Agent
# ─────────────────────────────────────────
def get_agent():
    index = get_index()

    # Tool 1 — Refund Policy
    refund_tool = get_policy_tool(
        index,
        policy_type="refund",
        tool_name="refund_policy_tool",
        description="""
        Search ShopEasy refund policy documents.
        Use this tool when:
        - Customer asks about refund eligibility
        - Customer asks about refund process or timeline
        - Customer asks about processing fee on refunds
        - Order is delayed and customer wants refund
        - Customer asks full refund or partial refund rules
        Do NOT use for return, warranty, or shipping questions.
        """
    )

    # Tool 2 — Shipping Policy
    shipping_tool = get_policy_tool(
        index,
        policy_type="shipping",
        tool_name="shipping_policy_tool",
        description="""
        Search ShopEasy shipping policy documents.
        Use this tool when:
        - Customer asks about delivery timelines
        - Customer asks about shipping charges
        - Customer asks about order delay reasons
        - Customer asks about order tracking
        - Customer asks about failed delivery attempts
        Do NOT use for refund, return, or warranty questions.
        """
    )

    # Tool 3 — Return Policy
    return_tool = get_policy_tool(
        index,
        policy_type="return",
        tool_name="return_policy_tool",
        description="""
        Search ShopEasy return policy documents.
        Use this tool when:
        - Customer wants to return a product
        - Customer asks about return eligibility
        - Customer asks about return window (how many days)
        - Customer asks about used product return rules
        - Customer asks about non-returnable products
        Do NOT use for refund, warranty, or shipping questions.
        """
    )

    # Tool 4 — Payment Policy
    payment_tool = get_policy_tool(
        index,
        policy_type="payment",
        tool_name="payment_policy_tool",
        description="""
        Search ShopEasy payment policy documents.
        Use this tool when:
        - Customer asks about accepted payment methods
        - Customer asks about EMI options
        - Customer asks about Cash on Delivery rules
        - Customer asks about failed transaction refund
        - Customer asks about payment security
        Do NOT use for refund, return, or warranty questions.
        """
    )

    # Tool 5 — Warranty Policy
    warranty_tool = get_policy_tool(
        index,
        policy_type="warranty",
        tool_name="warranty_policy_tool",
        description="""
        Search ShopEasy warranty policy documents.
        Use this tool when:
        - Customer reports a product defect
        - Customer asks about warranty coverage
        - Customer asks about warranty claim process
        - Customer asks about replacement or repair
        - Customer wants to know if issue is covered under warranty
        Do NOT use for refund, return, or shipping questions.
        """
    )

    # Tool 6 — Order Lookup (PostgreSQL)
    order_tool = FunctionTool.from_defaults(
        fn=lookup_order,
        name="order_lookup_tool",
        description="""
        Look up order status and details from database.
        Use this tool when:
        - Customer provides an order ID
        - Customer asks about order status
        - Customer asks if order is delayed
        - Customer asks about expected delivery date
        Input: order_id as string example 1234
        """
    )

    # Tool 7 — Calculator
    calculator_tool = FunctionTool.from_defaults(
        fn=calculate_refund,
        name="calculator_tool",
        description="""
        Calculate final refund amount after deducting processing fee.
        Use this tool when:
        - Customer asks to calculate refund amount
        - Customer wants to know exact amount they will receive
        - Need to deduct processing fee from original amount
        Input: amount in Rs. and fee_percent as number
        Example: amount=2500 fee_percent=10
        """
    )

    # ReAct Agent — new workflow API
    agent = ReActAgent(
        tools=[
            refund_tool,
            shipping_tool,
            return_tool,
            payment_tool,
            warranty_tool,
            order_tool,
            calculator_tool
        ],
        llm=Settings.llm
    )

    print("✅ ReAct Agent ready!")
    return agent


# ─────────────────────────────────────────
# Run Agent with Evaluation + Retry
# ─────────────────────────────────────────
async def run_agent_with_evaluation(agent, query: str, max_retries: int = 3) -> dict:
    attempt = 0

    while attempt < max_retries:
        attempt += 1
        print(f"🔄 Attempt {attempt}...")

        current_query = query if attempt == 1 else f"""
            You are a helpful ShopEasy customer support agent.
            Answer strictly based on ShopEasy policies only.
            Be precise and complete in your answer.
            Customer question: {query}
            """

        # Step 1 — run agent
        ctx      = Context(agent)
        response = await agent.run(current_query, ctx=ctx)

        # Step 2 — evaluate
        result      = evaluate_response(query, response)
        faith_score = result["faithfulness"]["score"]
        rel_score   = result["relevancy"]["score"]

        print(f"📊 Faithfulness: {faith_score} | Relevancy: {rel_score}")

        # Step 3 — check scores
        if faith_score == 1.0 and rel_score == 1.0:
            print("✅ Evaluation passed!")
            return {
                "answer"       : str(response),
                "faithfulness" : faith_score,
                "relevancy"    : rel_score,
                "status"       : "passed",
                "attempts"     : attempt
            }

        print(f"⚠️ Evaluation failed — retrying...")

    # max retries reached
    print("❌ Max retries reached!")
    return {
        "answer"       : str(response),
        "faithfulness" : faith_score,
        "relevancy"    : rel_score,
        "status"       : "max_retries_reached",
        "attempts"     : attempt
    }


# ─────────────────────────────────────────
# Main — Test
# ─────────────────────────────────────────
# if __name__ == "__main__":
#     agent = get_agent()

#     test_queries = [
#         "My order #1234 is delayed, what is the refund policy and calculate refund for Rs.2500 with 10% processing fee?",
#         # "I bought shoes, used for 3 days, doesn't suit me. What is the return policy?",
#         # "My product has a manufacturing defect. What are my warranty options?",
#     ]

#     async def main():
#         for q in test_queries:
#             print(f"\n🔍 Query: {q}")
#             result = await run_agent_with_evaluation(agent, q)
#             print(f"💬 Answer: {result['answer']}")
#             print(f"📊 Faithfulness: {result['faithfulness']} | Relevancy: {result['relevancy']}")
#             print(f"✅ Status: {result['status']} | Attempts: {result['attempts']}")
#             print("-" * 60)

#     asyncio.run(main())