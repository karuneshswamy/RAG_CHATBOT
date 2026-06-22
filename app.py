"""
Flask Web UI for the RAG Chatbot
Run:  python app.py
Then open http://localhost:5000
"""

import warnings
import urllib3
import time
from flask import Flask, request, jsonify, render_template
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from transformers import T5ForConditionalGeneration, T5Tokenizer
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_VECTOR, EMBED_MODEL, LLM_MODEL

warnings.filterwarnings("ignore")
urllib3.disable_warnings()

app = Flask(__name__)

# ── Load models once at startup ────────────────────────────────────────────────
print("⏳  Loading models…")
es        = Elasticsearch(ES_HOST, basic_auth=(ES_USER, ES_PASSWORD), verify_certs=False)
embed     = SentenceTransformer(EMBED_MODEL)
tokenizer = T5Tokenizer.from_pretrained(LLM_MODEL)
llm       = T5ForConditionalGeneration.from_pretrained(LLM_MODEL)
print("✅  Models ready — visit http://localhost:5000")


# ── RAG helpers ────────────────────────────────────────────────────────────────
def retrieve(question: str, top_k: int = 3) -> list[dict]:
    q_vec = embed.encode(question).tolist()
    resp  = es.search(
        index=INDEX_VECTOR,
        query={
            "multi_match": {
                "query":  question,
                "fields": ["name^2", "description"],
            }
        },
        knn={
            "field":          "embedding",
            "query_vector":   q_vec,
            "k":              top_k,
            "num_candidates": top_k * 4,
        },
        size=top_k,
        _source=["name", "description", "price"],
    )
    return [h["_source"] for h in resp["hits"]["hits"]]


def build_prompt(question: str, docs: list[dict]) -> str:
    context_lines = [
        f"- {d['name']}: {d['description']}  Price: ${d['price']}"
        for d in docs
    ]
    context = "\n".join(context_lines)
    return f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"


def generate_answer(prompt: str) -> str:
    inputs  = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
    outputs = llm.generate(**inputs, max_new_tokens=150)
    return tokenizer.decode(outputs[0], skip_special_tokens=True).strip()


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html",
                           embed_model=EMBED_MODEL,
                           llm_model=LLM_MODEL,
                           es_host=ES_HOST)


@app.route("/chat", methods=["POST"])
def chat():
    data     = request.get_json()
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"error": "Empty question"}), 400

    t0   = time.time()
    docs = retrieve(question)
    prompt = build_prompt(question, docs)
    answer = generate_answer(prompt)
    elapsed = round(time.time() - t0, 2)

    return jsonify({
        "answer":   answer,
        "sources":  docs,
        "prompt":   prompt,
        "elapsed":  elapsed,
    })


if __name__ == "__main__":
    app.run(debug=False, port=5000)
