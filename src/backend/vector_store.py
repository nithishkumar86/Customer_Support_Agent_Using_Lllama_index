# src/backend/vector_store.py

import os
import time
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv

load_dotenv()

INDEX_NAME = "shopeasy-support"
DIMENSION  = 384  # BAAI/bge-small-en-v1.5


def get_pinecone_client():
    return Pinecone(api_key=os.getenv("PINECONE_API_KEY"))


def create_index_if_not_exists():
    pc = get_pinecone_client()

    if not pc.has_index(INDEX_NAME):
        print(f"🆕 Creating Pinecone index: {INDEX_NAME}")
        pc.create_index(
            name=INDEX_NAME,
            dimension=DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1")
        )
        while not pc.describe_index(INDEX_NAME).status["ready"]:
            print("⏳ Waiting for index to be ready...")
            time.sleep(3)
        print(f"✅ Pinecone index created: {INDEX_NAME}")

    return pc.Index(INDEX_NAME)


def check_index_has_vectors():
    pc    = get_pinecone_client()
    index = pc.Index(INDEX_NAME)
    stats = index.describe_index_stats()
    total = stats['total_vector_count']  # ✅ # View stats for the index
    print(f"📊 Total vectors in Pinecone: {total}")
    return total > 0

# response looks like 

# {'dimension': 1024,
#  'index_fullness': 0.0,
#  'metric': 'cosine',
#  'namespaces': {'example-namespace': {'vector_count': 50}},
#  'total_vector_count': 50,
#  'vector_type': 'dense'}
