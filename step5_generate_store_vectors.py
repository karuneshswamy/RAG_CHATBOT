"""
Step 5 — Generate embeddings and store in vector index
========================================================
Uses all-MiniLM-L6-v2 (free, local, 384-dim).
No API key. No cost. No internet call at inference time.

Flow:
  description text  →  SentenceTransformer  →  384-dim vector  →  Elasticsearch
"""

import urllib3
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_VECTOR, EMBED_MODEL

urllib3.disable_warnings()

es    = Elasticsearch(ES_HOST, basic_auth=(ES_USER, ES_PASSWORD), verify_certs=False)
model = SentenceTransformer(EMBED_MODEL)

print(f"✅  Loaded embedding model: {EMBED_MODEL}")

# ── Same catalogue as step 2 ─────────────────────────────────────────────────
DOCS = [
    {"name": "iPhone 16",        "description": "Apple smartphone with AI features and advanced camera",       "price": 999},
    {"name": "Samsung Galaxy S25","description": "Android flagship phone with powerful processor",              "price": 899},
    {"name": "MacBook Pro M4",   "description": "Apple laptop with M4 chip, perfect for developers",          "price": 1999},
    {"name": "Dell XPS 15",      "description": "Windows laptop with 4K OLED display for professionals",      "price": 1799},
    {"name": "Sony WH-1000XM6",  "description": "Premium noise-cancelling wireless headphones",               "price": 349},
    {"name": "iPad Pro 13",      "description": "Apple tablet with M4 chip and Apple Pencil support",         "price": 1099},
    {"name": "Google Pixel 9",   "description": "Android phone with Google AI and best-in-class photography", "price": 799},
    {"name": "Logitech MX Keys", "description": "Wireless keyboard designed for creators and programmers",    "price": 99},
]

# ── Embed and insert ──────────────────────────────────────────────────────────
texts = [d["description"] for d in DOCS]
print(f"\n⏳  Generating embeddings for {len(texts)} documents…")
embeddings = model.encode(texts, show_progress_bar=True)
print(f"    Embedding shape: {embeddings.shape}   (docs × dims)")

for i, (doc, emb) in enumerate(zip(DOCS, embeddings), start=1):
    doc_with_vec = {**doc, "embedding": emb.tolist()}
    resp = es.index(index=INDEX_VECTOR, id=i, document=doc_with_vec)
    print(f"  [{i}] {doc['name']:25s}  →  {resp['result']}")

es.indices.refresh(index=INDEX_VECTOR)
print(f"\n✅  {len(DOCS)} documents with embeddings stored in '{INDEX_VECTOR}'")
