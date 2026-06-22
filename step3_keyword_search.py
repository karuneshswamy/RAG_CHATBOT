"""
Step 3 — Keyword Search (BM25)
================================
Elasticsearch tokenises the query and ranks docs using BM25.

Flow:
  User query  →  Tokenisation  →  BM25 ranking  →  Results
"""

import json
import urllib3
from elasticsearch import Elasticsearch
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_KEYWORD

urllib3.disable_warnings()

es = Elasticsearch(ES_HOST, basic_auth=(ES_USER, ES_PASSWORD), verify_certs=False)


def keyword_search(query: str, size: int = 3) -> list[dict]:
    """Run a BM25 match query against the products index."""
    resp = es.search(
        index=INDEX_KEYWORD,
        query={
            "multi_match": {
                "query": query,
                "fields": ["name^2", "description"],   # name weighted 2×
            }
        },
        size=size,
    )
    return resp["hits"]["hits"]


# ── Demo ──────────────────────────────────────────────────────────────────────
queries = ["smartphone", "laptop developer", "noise cancelling"]

for q in queries:
    print(f"\n🔍 Query: '{q}'")
    print("─" * 50)
    hits = keyword_search(q)
    if not hits:
        print("   No results.")
    for h in hits:
        src = h["_source"]
        print(f"  Score {h['_score']:.4f}  │  {src['name']:25s}  ${src['price']}")
        print(f"           │  {src['description']}")
