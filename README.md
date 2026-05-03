# 🚀 VectorVault — Intelligent RAG Learning System

VectorVault is an end-to-end **Retrieval-Augmented Generation (RAG)** system that transforms raw content (YouTube videos, PDFs, web pages, and text) into structured, explainable learning outputs.

It combines **LLMs + vector search + evaluation frameworks** to deliver grounded, reliable answers while avoiding hallucinations.

---

## 🧠 What This Project Does

* 📥 Ingests content from:

  * YouTube videos (transcripts)
  * PDFs / Word documents
  * Web URLs
  * Manual text input

* 🔍 Converts content into embeddings and stores in a vector database

* 🤖 Uses an LLM to generate **structured learning responses**

* 📊 Evaluates RAG performance using **LangSmith metrics**

---

## ⚙️ Tech Stack

### Backend

* FastAPI
* LangChain
* FAISS (Vector Store)
* Sentence Transformers (Embeddings)
* OpenRouter (LLM access)

### Frontend

* React (Vite)
* Interactive UI for ingestion + Q&A

### Evaluation

* LangSmith
* Custom evaluators:

  * Semantic Similarity
  * Faithfulness (LLM Judge)
  * Context Relevance

---

## 🏗️ System Architecture

```
User Input (PDF / YouTube / URL)
        ↓
Text Extraction & Cleaning
        ↓
Chunking + Embeddings
        ↓
Vector Database (FAISS)
        ↓
Retriever (MMR + Top-K)
        ↓
LLM (OpenRouter)
        ↓
Structured JSON Output (UI)
        ↓
LangSmith Evaluation
```

---

## 🔍 Key Features

### ✅ Structured Learning Output

Instead of raw answers, the system generates:

* Step-by-step explanations
* Key concepts
* Learning flow
* Real-world analogies

---

### ✅ Grounded Responses (No Hallucination)

* Strict prompt constraints
* Context-only answering
* "Not available in context" fallback

---

### ✅ Multi-Source Ingestion

Supports real-world messy data:

* YouTube transcripts
* Documents
* Web content

---

### ✅ Query Understanding Layer

Improves retrieval using:

* Query expansion (e.g., "example" → "use case, instance")
* Better semantic matching

---

### ✅ Retrieval Optimization

* Chunking strategy tuning
* MMR-based retriever
* Top-K optimization

---

## 📊 RAG Evaluation (Core Highlight)

This project goes beyond building RAG — it **evaluates and improves it systematically**.

### Metrics Used

| Metric                  | Purpose                                  |
| ----------------------- | ---------------------------------------- |
| **Context Relevance**   | Did retriever fetch correct data?        |
| **Faithfulness**        | Is answer grounded in context?           |
| **Semantic Similarity** | Does answer align with expected meaning? |

---

### 🧠 Key Insights from Evaluation

* Retrieval quality reached **~1.0 consistency**
* Identified mismatch between:

  * dataset answers vs generated answers
* Improved grounding using stricter prompts
* Reduced hallucinations significantly
* Implemented query expansion to fix retrieval gaps

---

### 🔁 Iterative Improvements

* Fixed retrieval failures (chunking + k tuning)
* Controlled LLM hallucination via prompt design
* Added evaluation-driven debugging
* Improved answer reliability across different inputs

---

## 🧪 Example Output

```json
{
  "title": "Attention Mechanism",
  "overview": "Attention helps models focus on relevant parts of input.",
  "step_by_step": [
    { "step": 1, "title": "Input", "explanation": "Tokens are processed" }
  ],
  "core_insight": "Attention selects important information"
}
```

---

## 🚀 Running the Project

### 1. Clone repo

```
git clone https://github.com/your-username/vectorvault.git
cd vectorvault
```

---

### 2. Backend setup

```
cd backend
pip install -r requirements.txt
```

Create `.env`:

```
OPENROUTER_API_KEY=your_key
LANGSMITH_API_KEY=your_key
```

Run:

```
uvicorn main:app --reload
```

---

### 3. Frontend setup

```
cd frontend
npm install
npm run dev
```

---

## ⚠️ Important Notes

* `.env` is not committed (contains secrets)
* Vector DB is generated at runtime
* Evaluation is optional and run separately

---

## 📈 CI Pipeline

* GitHub Actions CI configured
* Backend dependency check
* Frontend build validation

---

## 🧠 What This Project Demonstrates

* Deep understanding of **RAG architecture**
* Ability to **debug LLM systems**
* Knowledge of **evaluation frameworks (LangSmith)**
* Experience with **real-world data ingestion**
* Strong grasp of **prompt engineering + retrieval tuning**

---

## 🔮 Future Improvements

* Hybrid search (BM25 + vector)
* Streaming responses
* Multi-document reasoning
* Real-time evaluation dashboard

---

## 🤝 Contributing

Open to contributions and improvements 🚀

---

## ⭐ Final Thought

> This project focuses not just on generating answers,
> but on **ensuring they are correct, grounded, and explainable**.

---
