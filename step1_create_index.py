"""
Step 1 — Create a keyword (BM25) index in Elasticsearch
=========================================================
Index: products
Fields: name (text), description (text), price (float)
"""

import urllib3
from elasticsearch import Elasticsearch
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_KEYWORD

urllib3.disable_warnings()   # suppress SSL warnings for local dev

# ── Connect ───────────────────────────────────────────────────────────────────
es = Elasticsearch(
    ES_HOST,
    basic_auth=(ES_USER, ES_PASSWORD),
    verify_certs=False,
)

print(f"✅ Connected to Elasticsearch  —  {es.info()['version']['number']}")

# ── Mapping ───────────────────────────────────────────────────────────────────
mapping = {
    "mappings": {
        "properties": {
            "name":        {"type": "text"},
            "description": {"type": "text"},
            "price":       {"type": "float"},
        }
    }
}

# ── Create ────────────────────────────────────────────────────────────────────
if es.indices.exists(index=INDEX_KEYWORD):
    es.indices.delete(index=INDEX_KEYWORD)
    print(f"🗑️  Deleted existing index  '{INDEX_KEYWORD}'")

es.indices.create(index=INDEX_KEYWORD, body=mapping)
print(f"🎉 Index '{INDEX_KEYWORD}' created successfully!")
