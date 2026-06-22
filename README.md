# 🤖 RAG Chatbot — 100% Local, 100% Free

A fully local Retrieval-Augmented Generation (RAG) chatbot built with:
- **Elasticsearch** — Hybrid BM25 + kNN vector search
- **all-MiniLM-L6-v2** — Local sentence embeddings (384-dim)
- **google/flan-t5-base** — Local LLM for answer generation
- **Flask** — Web UI for chatting

No OpenAI. No Azure. No API keys. No cost.

---

## 🏗️ Architecture

```
User Question
     ↓
Generate Embedding (all-MiniLM-L6-v2)
     ↓
Hybrid Search in Elasticsearch (BM25 + kNN)
     ↓
Retrieved product docs → Build context prompt
     ↓
Flan-T5-Base LLM generates answer
     ↓
Final Answer
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- Elasticsearch 8.x running locally on `https://localhost:9200`

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure
```bash
cp config.example.py config.py
# Edit config.py with your Elasticsearch password
```

### 4. Run setup steps (one-time)
```bash
python step1_create_index.py        # Create keyword index
python step2_insert_docs.py         # Insert product documents
python step3_keyword_search.py      # Test keyword search
python step4_create_vector_index.py # Create vector index
python step5_generate_store_vectors.py # Generate & store embeddings
python step6_vector_search.py       # Test vector search
python step7_hybrid_search.py       # Test hybrid search
```

### 5. Launch the Web UI
```bash
python app.py
# Open http://localhost:5000
```

### 6. Or run the CLI demo
```bash
python step8_rag_chatbot.py --demo
```

---

## 📦 Product Catalog (8 items)
| Product | Price |
|---|---|
| iPhone 16 | $999 |
| Samsung Galaxy S25 | $899 |
| MacBook Pro M4 | $1999 |
| Dell XPS 15 | $1799 |
| Sony WH-1000XM6 | $349 |
| iPad Pro 13 | $1099 |
| Google Pixel 9 | $799 |
| Logitech MX Keys | $99 |

---

## 🗂️ Project Structure
```
├── config.example.py          # Config template (copy to config.py)
├── requirements.txt           # Python dependencies
├── app.py                     # Flask Web UI backend
├── templates/
│   └── index.html             # Chat UI frontend
├── step1_create_index.py      # Create ES keyword index
├── step2_insert_docs.py       # Insert documents
├── step3_keyword_search.py    # Keyword search demo
├── step4_create_vector_index.py # Create ES vector index
├── step5_generate_store_vectors.py # Embed & store vectors
├── step6_vector_search.py     # kNN vector search demo
├── step7_hybrid_search.py     # Hybrid BM25+kNN demo
├── step8_rag_chatbot.py       # Full RAG pipeline (CLI)
└── run_all.py                 # Run all steps sequentially
```

---

## 🔧 Tech Stack
| Component | Tool |
|---|---|
| Vector DB | Elasticsearch 8.x |
| Embeddings | sentence-transformers |
| LLM | Hugging Face Transformers (Flan-T5) |
| Web Framework | Flask |
| Search | BM25 + kNN Hybrid |
