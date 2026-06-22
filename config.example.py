# ─────────────────────────────────────────────
#  Central config — copy this file to config.py and fill in your values
# ─────────────────────────────────────────────

ES_HOST     = "https://localhost:9200"
ES_USER     = "elastic"
ES_PASSWORD = "YOUR_ELASTICSEARCH_PASSWORD"   # ← your auto-generated password

# Index names
INDEX_KEYWORD = "products"
INDEX_VECTOR  = "products_vector"

# Embedding model (free, local, 384-dim)
EMBED_MODEL = "all-MiniLM-L6-v2"

# Local LLM for RAG (free, ~300 MB, runs on CPU)
LLM_MODEL = "google/flan-t5-base"
