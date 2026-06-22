"""
Step 4 — Create a vector index
================================
Index: products_vector
Extra field: embedding (dense_vector, 384-dim, cosine similarity)

Why 384?
  all-MiniLM-L6-v2  →  384-dim  (free, local)
  Azure OpenAI ada  →  1536-dim (paid API)
"""

import urllib3
from elasticsearch import Elasticsearch
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_VECTOR

urllib3.disable_warnings()

es = Elasticsearch(ES_HOST, basic_auth=(ES_USER, ES_PASSWORD), verify_certs=False)

# ── Mapping with dense_vector field ───────────────────────────────────────────
mapping = {
    "mappings": {
        "properties": {
            "name":        {"type": "text"},
            "description": {"type": "text"},
            "price":       {"type": "float"},
            "embedding": {
                "type":       "dense_vector",
                "dims":       384,
                "index":      True,
                "similarity": "cosine",     # cosine distance for semantic search
            },
        }
    }
}

# ── Create ────────────────────────────────────────────────────────────────────
if es.indices.exists(index=INDEX_VECTOR):
    es.indices.delete(index=INDEX_VECTOR)
    print(f"🗑️  Deleted existing index  '{INDEX_VECTOR}'")

es.indices.create(index=INDEX_VECTOR, body=mapping)
print(f"🎉 Vector index '{INDEX_VECTOR}' created!")
print("   dense_vector field: 384 dims, cosine similarity")
