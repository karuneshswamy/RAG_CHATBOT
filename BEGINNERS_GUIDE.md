# 📚 Beginner's Guide: Understanding Local RAG Step-by-Step

This guide is designed to help you understand how each step in this project works, why we do it, and how to run it.

---

## 🧭 What is RAG?
**RAG (Retrieval-Augmented Generation)** is a technique used to give an AI model (LLM) access to custom data (like our product catalog) that it wasn't originally trained on.

Instead of sending your database to a public cloud or fine-tuning a massive model, RAG works in three simple phases locally on your PC:
1. **Retrieve**: Search your database for documents relevant to the user's question.
2. **Augment**: Stuff those matching documents into a prompt template as "Context".
3. **Generate**: Ask a local AI model (Flan-T5) to read the context and write the answer.

---

## 🛠️ Setup: Before you start
Before running the steps, make sure you configure your credentials:
1. Copy `config.example.py` to `config.py`.
2. Open `config.py` and replace `YOUR_ELASTICSEARCH_PASSWORD` with your actual Elasticsearch password.

---

## 🚶‍♂️ Step-by-Step Pipeline Walkthrough

### 📂 Phase 1: Keyword-Only Search (Traditional DB Setup)

#### **Step 1: Create Keyword Index**
* **What it does**: Creates an empty container (index) in Elasticsearch called `products`. This is like creating a table in a relational database.
* **How to run**:
  ```bash
  python step1_create_index.py
  ```

#### **Step 2: Insert Documents**
* **What it does**: Populates the `products` index with 8 test items (iPhones, MacBooks, Sony headphones, etc.).
* **How to run**:
  ```bash
  python step2_insert_docs.py
  ```

#### **Step 3: Keyword Search (BM25)**
* **What it does**: Searches our database using standard word-matching. If you search "Apple phone", it looks for the exact words "Apple" and "phone".
* **Limitations**: If you search for *"mobile device with Siri"*, keyword search might fail because the document contains *"Apple smartphone"* and *"AI features"*, but not the exact words "mobile device".
* **How to run**:
  ```bash
  python step3_keyword_search.py
  ```

---

### 🧠 Phase 2: Vector Search (AI-Powered Matching)

#### **Step 4: Create Vector Index**
* **What it does**: Creates a new, specialized index called `products_vector`. It tells Elasticsearch: *"We are going to store math vectors (embeddings) with 384 dimensions, and we want to compare them using Cosine similarity."*
* **How to run**:
  ```bash
  python step4_create_vector_index.py
  ```

#### **Step 5: Generate & Store Vectors**
* **What it does**: 
  1. Downloads a small embedding model (`all-MiniLM-L6-v2`) that runs on your CPU.
  2. Translates each of our 8 product descriptions into a list of 384 floating-point numbers.
  3. Saves the products along with these lists (embeddings) to the database.
* **Why?**: A vector embedding represents the **semantic meaning** of text. Text with similar meaning points to similar coordinates in vector space.
* **How to run**:
  ```bash
  python step5_generate_store_vectors.py
  ```

#### **Step 6: Vector (kNN) Search**
* **What it does**: Performs a nearest-neighbor (kNN) search. It converts your search query into a vector and finds the products whose vectors are mathematically closest to it.
* **The Magic**: Searching *"wireless music"* will find the **Sony headphones** even if the product text doesn't contain the word *"music"*, because the AI understands that "headphones" and "music" are conceptually related.
* **How to run**:
  ```bash
  python step6_vector_search.py
  ```

---

### 🤝 Phase 3: Hybrid Search & RAG (The Chatbot)

#### **Step 7: Hybrid Search**
* **What it does**: Combines Keyword Search (BM25) and Vector Search (kNN) into a single query.
* **Why?**: Keyword search is great at matching exact SKU codes or model numbers (like "S25" or "M4"). Vector search is great at matching conceptual descriptions (like "affordable sound devices"). Hybrid search gives you the best of both worlds.
* **How to run**:
  ```bash
  python step7_hybrid_search.py
  ```

#### **Step 8: The RAG Chatbot (CLI)**
* **What it does**: Integrates everything. It runs the hybrid search, takes the top 3 documents, structures them into a text block, and feeds it to `google/flan-t5-base` (which runs locally on your CPU) to generate a conversational answer.
* **How to run**:
  ```bash
  python step8_rag_chatbot.py --demo
  ```

---

## 🌐 Running the Web User Interface (UI)
Instead of typing commands in a terminal, you can run a interactive chatbot web app:

```bash
python app.py
```
* **How to view**: Open your browser and go to `http://localhost:5000`
* **What it does**: Provides a clean chat interface. When you send a message, it shows:
  1. The AI's generated response.
  2. The exact **retrieved product cards** that were used as context (complete with prices and descriptions).
  3. How long it took to process the query.
