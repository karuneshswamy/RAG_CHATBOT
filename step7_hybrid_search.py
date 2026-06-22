"""
Step 7 — Hybrid Search  (BM25 + Vector)
=========================================
Elasticsearch merges BM25 and kNN scores using Reciprocal Rank Fusion (RRF).

Final score  =  BM25 score  +  kNN similarity score

Flow:
  query  →  BM25 (keyword)  ─┐
                               ├─→  RRF merge  →  Final ranking
  query  →  kNN  (semantic)  ─┘
"""

import urllib3
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_VECTOR, EMBED_MODEL

urllib3.disable_warnings()

es    = Elasticsearch(ES_HOST, basic_auth=(ES_USER, ES_PASSWORD), verify_certs=False)
model = SentenceTransformer(EMBED_MODEL)


def hybrid_search(query: str, k: int = 3) -> list[dict]:
    """Run BM25 + kNN together — best of both worlds."""
    q_vec = model.encode(query).tolist()
    resp  = es.search(
        index=INDEX_VECTOR,
        # ── BM25 leg ────────────────────────────────────────────────────────
        query={
            "multi_match": {
                "query":  query,
                "fields": ["name^2", "description"],
            }
        },
        # ── kNN leg ─────────────────────────────────────────────────────────
        knn={
            "field":          "embedding",
            "query_vector":   q_vec,
            "k":              k,
            "num_candidates": k * 4,
        },
        size=k,
        _source=["name", "description", "price"],
    )
    return resp["hits"]["hits"]


# ── Demo ──────────────────────────────────────────────────────────────────────
queries = [
    "AI phone",
    "developer laptop",
    "wireless headphones",
]

for q in queries:
    print(f"\n⚡ Hybrid query: '{q}'")
    print("─" * 55)
    for h in hybrid_search(q):
        src = h["_source"]
        print(f"  Score {h['_score']:.4f}  │  {src['name']:25s}  ${src['price']}")
        print(f"           │  {src['description']}")
