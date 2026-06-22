"""
Step 6 — Vector (Semantic) Search via KNN
==========================================
Finds documents whose meaning is close to the query —
even if they share no keywords.

Flow:
  query text  →  embed  →  kNN in Elasticsearch  →  ranked results
"""

import urllib3
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_VECTOR, EMBED_MODEL

urllib3.disable_warnings()

es    = Elasticsearch(ES_HOST, basic_auth=(ES_USER, ES_PASSWORD), verify_certs=False)
model = SentenceTransformer(EMBED_MODEL)


def vector_search(query: str, k: int = 3) -> list[dict]:
    """Encode the query and run kNN search."""
    q_vec = model.encode(query).tolist()
    resp  = es.search(
        index=INDEX_VECTOR,
        knn={
            "field":         "embedding",
            "query_vector":  q_vec,
            "k":             k,
            "num_candidates": k * 4,
        },
        _source=["name", "description", "price"],
    )
    return resp["hits"]["hits"]


# ── Demo ──────────────────────────────────────────────────────────────────────
# Note: none of these queries exactly match stored descriptions
queries = [
    "AI mobile phone",            # →  iPhone 16  (semantic match)
    "coding machine for devs",    # →  MacBook Pro
    "mute background sound",      # →  Sony WH headphones
]

for q in queries:
    print(f"\n🔍 Semantic query: '{q}'")
    print("─" * 55)
    for h in vector_search(q):
        src = h["_source"]
        print(f"  Score {h['_score']:.4f}  │  {src['name']:25s}  ${src['price']}")
        print(f"           │  {src['description']}")
