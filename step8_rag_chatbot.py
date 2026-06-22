"""
Step 8 — Simple RAG Chatbot  (100% Free, 100% Local)
======================================================
Architecture:
  User question
       ↓
  Generate embedding  (all-MiniLM-L6-v2, free)
       ↓
  Hybrid Search in Elasticsearch  (BM25 + kNN)
       ↓
  Retrieved product docs  →  Build context string
       ↓
  Flan-T5-Base LLM  (google/flan-t5-base, free, runs on CPU)
       ↓
  Final answer

No Azure. No OpenAI. No API key. No cost.
"""

import warnings
import urllib3
import textwrap
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from transformers import T5ForConditionalGeneration, T5Tokenizer
from config import ES_HOST, ES_USER, ES_PASSWORD, INDEX_VECTOR, EMBED_MODEL, LLM_MODEL

warnings.filterwarnings("ignore")
urllib3.disable_warnings()

# ══════════════════════════════════════════════════════════════════════════════
#  1.  Load models  (first run downloads ~300 MB for flan-t5-base)
# ══════════════════════════════════════════════════════════════════════════════
print("⏳  Loading models — this may take a minute on first run…\n")

es    = Elasticsearch(ES_HOST, basic_auth=(ES_USER, ES_PASSWORD), verify_certs=False)
embed = SentenceTransformer(EMBED_MODEL)
tokenizer = T5Tokenizer.from_pretrained(LLM_MODEL)
llm       = T5ForConditionalGeneration.from_pretrained(LLM_MODEL)

print(f"✅  Embedding model : {EMBED_MODEL}")
print(f"✅  LLM             : {LLM_MODEL}")
print(f"✅  Elasticsearch   : {ES_HOST}\n")


# ══════════════════════════════════════════════════════════════════════════════
#  2.  Retrieval — hybrid search
# ══════════════════════════════════════════════════════════════════════════════
def retrieve(question: str, top_k: int = 3) -> list[dict]:
    """
    Hybrid BM25 + kNN search.
    Returns a list of _source dicts.
    """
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


# ══════════════════════════════════════════════════════════════════════════════
#  3.  Augmentation — build the prompt
# ══════════════════════════════════════════════════════════════════════════════
def build_prompt(question: str, docs: list[dict]) -> str:
    """
    Construct a prompt string that Flan-T5 can answer from.
    Format:
        Context:
        - <name>: <description>  Price: $<price>
        ...
        Question: <question>
        Answer:
    """
    context_lines = []
    for d in docs:
        context_lines.append(
            f"- {d['name']}: {d['description']}  Price: ${d['price']}"
        )
    context = "\n".join(context_lines)
    return (
        f"Context:\n{context}\n\n"
        f"Question: {question}\n"
        f"Answer:"
    )


# ══════════════════════════════════════════════════════════════════════════════
#  4.  Generation — ask the LLM
# ══════════════════════════════════════════════════════════════════════════════
def generate_answer(prompt: str) -> str:
    inputs  = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
    outputs = llm.generate(**inputs, max_new_tokens=150)
    return tokenizer.decode(outputs[0], skip_special_tokens=True).strip()


# ══════════════════════════════════════════════════════════════════════════════
#  5.  Full RAG pipeline
# ══════════════════════════════════════════════════════════════════════════════
def rag(question: str) -> str:
    print(f"\n{'═'*60}")
    print(f"  Question  : {question}")
    print(f"{'─'*60}")

    # Retrieve
    docs = retrieve(question)
    print("  Retrieved :")
    for d in docs:
        print(f"    • {d['name']}  (${d['price']})")

    # Augment
    prompt = build_prompt(question, docs)
    print(f"\n  Prompt sent to LLM:\n")
    for line in prompt.split("\n"):
        print(f"    {line}")

    # Generate
    answer = generate_answer(prompt)
    print(f"\n  ✨ Answer  : {answer}")
    print(f"{'═'*60}")
    return answer


# ══════════════════════════════════════════════════════════════════════════════
#  6.  Interactive chatbot loop
# ══════════════════════════════════════════════════════════════════════════════
DEMO_QUESTIONS = [
    "Which phone has AI features?",
    "What is the best laptop for developers?",
    "Tell me about noise cancelling headphones.",
    "Which products are made by Apple?",
    "What is the cheapest product?",
]

def run_demo():
    """Run all demo questions automatically."""
    print("\n🤖  RAG Chatbot  —  Demo Mode")
    for q in DEMO_QUESTIONS:
        rag(q)


def run_interactive():
    """Interactive Q&A loop."""
    print("\n🤖  RAG Chatbot  —  Type 'quit' to exit\n")
    while True:
        try:
            q = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nBye!")
            break
        if not q:
            continue
        if q.lower() in {"quit", "exit", "q"}:
            print("Bye!")
            break
        rag(q)


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        run_demo()
    else:
        # Default: run demo questions then enter interactive mode
        run_demo()
        print("\n\n" + "="*60)
        print("Demo complete! Now entering interactive mode…")
        print("="*60)
        run_interactive()
