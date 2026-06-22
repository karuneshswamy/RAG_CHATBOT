"""
Step 2 — Insert documents into the keyword index
=================================================
Inserts a small product catalogue into the 'products' index.
"""

import urllib3
from elasticsearch import Elasticsearch
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_KEYWORD

urllib3.disable_warnings()

es = Elasticsearch(ES_HOST, basic_auth=(ES_USER, ES_PASSWORD), verify_certs=False)

# ── Product catalogue ─────────────────────────────────────────────────────────
DOCS = [
    {
        "name": "iPhone 16",
        "description": "Apple smartphone with AI features and advanced camera",
        "price": 999,
    },
    {
        "name": "Samsung Galaxy S25",
        "description": "Android flagship phone with powerful processor",
        "price": 899,
    },
    {
        "name": "MacBook Pro M4",
        "description": "Apple laptop with M4 chip, perfect for developers",
        "price": 1999,
    },
    {
        "name": "Dell XPS 15",
        "description": "Windows laptop with 4K OLED display for professionals",
        "price": 1799,
    },
    {
        "name": "Sony WH-1000XM6",
        "description": "Premium noise-cancelling wireless headphones",
        "price": 349,
    },
    {
        "name": "iPad Pro 13",
        "description": "Apple tablet with M4 chip and Apple Pencil support",
        "price": 1099,
    },
    {
        "name": "Google Pixel 9",
        "description": "Android phone with Google AI and best-in-class photography",
        "price": 799,
    },
    {
        "name": "Logitech MX Keys",
        "description": "Wireless keyboard designed for creators and programmers",
        "price": 99,
    },
]

# ── Insert ────────────────────────────────────────────────────────────────────
for i, doc in enumerate(DOCS, start=1):
    resp = es.index(index=INDEX_KEYWORD, id=i, document=doc)
    print(f"  [{i}] {doc['name']:25s}  →  {resp['result']}")

es.indices.refresh(index=INDEX_KEYWORD)
print(f"\n✅  {len(DOCS)} documents inserted into '{INDEX_KEYWORD}'")
