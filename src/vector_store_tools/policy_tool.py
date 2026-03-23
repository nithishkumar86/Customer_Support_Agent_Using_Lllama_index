from llama_index.core.tools import FunctionTool, QueryEngineTool
from llama_index.core.agent import ReActAgent
from llama_index.core.vector_stores import (
    MetadataFilters,
    MetadataFilter,
    FilterOperator
)


# ─────────────────────────────────────────
# Policy Search Tool with Metadata Filter
# ─────────────────────────────────────────

def get_policy_tool(index, policy_type, tool_name, description):
    filters = MetadataFilters(filters=[
        MetadataFilter(
            key="policy_type",
            value=policy_type,
            operator=FilterOperator.EQ
        )
    ])
    query_engine = index.as_query_engine(
        similarity_top_k=3,
        filters=filters,
        vector_store_query_mode="hybrid",  # ✅
        alpha=0.5                          # ✅
    )
    
    return QueryEngineTool.from_defaults(
        query_engine=query_engine,
        name=tool_name,
        description=description
    )


# MetadataFilter → filters chunks where policy_type="refund"
#         ↓
# Pinecone similarity search on FILTERED chunks only
#         ↓
# returns top 3 relevant chunk vectors + node_ids ✅
#         ↓
# LlamaIndex uses node_ids
#         ↓
# fetches original text from PostgreSQL docstore ✅
#         ↓
# text sent to LLM
#         ↓
# Final answer! 🎯