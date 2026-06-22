"""
run_all.py — Runs all steps end-to-end in the correct order.
Useful for a fresh setup demonstration.
"""

import subprocess, sys

STEPS = [
    ("Step 1 — Create keyword index",     "step1_create_index.py"),
    ("Step 2 — Insert documents",         "step2_insert_docs.py"),
    ("Step 3 — Keyword (BM25) search",    "step3_keyword_search.py"),
    ("Step 4 — Create vector index",      "step4_create_vector_index.py"),
    ("Step 5 — Generate & store vectors", "step5_generate_store_vectors.py"),
    ("Step 6 — Vector (kNN) search",      "step6_vector_search.py"),
    ("Step 7 — Hybrid search",            "step7_hybrid_search.py"),
]

print("=" * 65)
print("  LOCAL RAG PIPELINE  —  Full Run")
print("=" * 65)

for label, script in STEPS:
    print(f"\n{'─'*65}")
    print(f"  ▶  {label}")
    print(f"{'─'*65}")
    result = subprocess.run([sys.executable, script], capture_output=False)
    if result.returncode != 0:
        print(f"\n❌  {script} failed — stopping.")
        sys.exit(1)

print("\n" + "=" * 65)
print("  ✅  All steps completed!  Launching RAG chatbot demo…")
print("=" * 65 + "\n")

subprocess.run([sys.executable, "step8_rag_chatbot.py", "--demo"])
