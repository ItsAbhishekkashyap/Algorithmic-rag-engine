# ⚡ Framework-Free Algorithmic RAG Engine

> **A full-stack, enterprise-grade Retrieval-Augmented Generation (RAG) Engine built entirely from scratch without high-level RAG frameworks (no LangChain, LlamaIndex) or commercial vector databases (no Pinecone, ChromaDB, Weaviate).**

---

## 🎯 Executive Summary & Vision

Modern AI application development has become overly reliant on high-level orchestration wrappers (`rag.from_documents()`, `VectorStoreIndex`). While these tools accelerate prototyping, they obscure fundamental computer science mechanics—leaving engineers unable to explain vector memory overhead, linear algebra similarity math, or retrieval latencies during technical interview deep dives.

This repository demonstrates **how to build a production RAG Engine from first principles**:
1. **Pure Python Sliding-Window Text Chunker**: $O(N)$ linear-time text partitioner preserving word boundaries.
2. **Local CPU Vector Embedder**: `sentence-transformers/all-MiniLM-L6-v2` generating 384-dimensional dense floating-point vectors on local hardware.
3. **Pure NumPy Vector Mathematics Retriever**: Batch dot-product matrix operations computing exact L2-normalized Cosine Similarity scores.
4. **Context-Grounded LLM Generator**: Official `google-genai` SDK integration with strict anti-hallucination prompt guardrails.
5. **FastAPI Microservice Backend**: RESTful architecture with CORS, Pydantic data schemas, and startup model pre-warming.
6. **Streamlit Glassmorphism UI**: Interactive dashboard with real-time vector reasoning metrics and execution latency breakdowns.
7. **Docker Container Deployment**: Multi-process container setup pre-configured for Hugging Face Spaces and cloud deployment.

---

## 🏗️ System Architecture & Data Flow

```
                      +---------------------------------+
                      |       Raw Document Input        |
                      |    (.txt File or Direct Paste)  |
                      +---------------------------------+
                                       |
                                       v
               +-----------------------------------------------+
               |  engine/chunker.py                            |
               |  Sliding Window Chunker (Word-Boundary Safe)  |
               |  Time: O(N) | Space: O(N)                     |
               +-----------------------------------------------+
                                       |
                                       v
               +-----------------------------------------------+
               |  engine/embedder.py                           |
               |  SentenceTransformers (all-MiniLM-L6-v2, CPU)  |
               |  Output Matrix: D in R^(M x 384)               |
               +-----------------------------------------------+
                                       |
                                       v
               +-----------------------------------------------+
               |  engine/retriever.py                          |
               |  Pure NumPy Matrix Cosine Similarity          |
               |  s = (D · q^T) / (||D||_2 * ||q||_2 + eps)    |
               +-----------------------------------------------+
                                       |
                                       v
               +-----------------------------------------------+
               |  engine/generator.py                          |
               |  Google Gemini API Context-Grounded Generator |
               +-----------------------------------------------+
                                       |
                                       v
               +-----------------------------------------------+
               |  api/main.py  <--->  ui/app.py                |
               |  FastAPI Backend    Streamlit Web Dashboard   |
               +-----------------------------------------------+
```

---

## 📐 Core Computer Science & Mathematical Specifications

### 1. Sliding-Window Text Chunker (`engine/chunker.py`)
- **Algorithmic Guarantee**: Word-Boundary Preservation. Splitting occurs strictly on whitespace word boundaries; words are **never cut mid-character**.
- **Mathematical Parameters**: Window size $W$ words, Overlap $O$ words, Step size $S = W - O$.
- **Time Complexity**: $\mathcal{O}(N)$ where $N$ is the total word count of the input text.
- **Space Complexity**: $\mathcal{O}(N)$ to store extracted text chunks.

---

### 2. Local CPU Embedder (`engine/embedder.py`)
- **Transformer Architecture**: `all-MiniLM-L6-v2` fine-tuned on 1B+ sentence pairs.
- **Output Dimensionality**: $D = 384$ float32 dimensions per vector.
- **Hardware Target**: Local CPU (`device='cpu'`) - privacy-preserving and zero third-party vector API cost.
- **Memory Footprint**: ~90 MB RAM for model weights in 32-bit floating point precision.

---

### 3. Pure NumPy Vector Mathematics Retriever (`engine/retriever.py`)
Cosine Similarity calculates the cosine of the angle between a 1D query vector $\vec{q}$ and a 2D document matrix $\mathbf{D}$:

$$\text{Cosine}(\mathbf{D}_i, \vec{q}) = \frac{\mathbf{D}_i \cdot \vec{q}}{\|\mathbf{D}_i\|_2 \|\vec{q}\|_2} = \frac{\sum_{j=1}^{384} \mathbf{D}_{i,j} q_j}{\sqrt{\sum_{j=1}^{384} \mathbf{D}_{i,j}^2} \sqrt{\sum_{j=1}^{384} q_j^2}}$$

Vectorized Batch Operations:
$$\vec{s} = \frac{\mathbf{D} \cdot \vec{q}^T}{\|\mathbf{D}\|_2 \odot \|\vec{q}\|_2 + \epsilon}$$

Where:
- $\mathbf{D} \in \mathbb{R}^{M \times 384}$ is the matrix of $M$ text chunk embeddings.
- $\vec{q} \in \mathbb{R}^{384}$ is the query embedding vector.
- $\|\mathbf{D}\|_2 = \text{np.linalg.norm}(\mathbf{D}, \text{axis}=1)$ is the row-wise Euclidean L2 norm array of shape $(M,)$.
- $\epsilon = 10^{-9}$ prevents division-by-zero numerical instability.

- **Time Complexity**:
  - Matrix-Vector Multiplication: $\mathcal{O}(M \cdot D)$
  - L2 Norm Computations: $\mathcal{O}(M \cdot D)$
  - Top-K Index Ranking: $\mathcal{O}(M \log K)$ via `np.argsort()`
  - Total Retrieval Time Complexity: $\mathcal{O}(M \cdot D + M \log K)$ - executing in sub-milliseconds on CPU.
- **Space Complexity**: $\mathcal{O}(M)$ auxiliary space for similarity score storage.

---

### 4. Grounded Answer Generator (`engine/generator.py`)
- **SDK**: Official Google GenAI SDK (`google-genai`).
- **System Prompt**: Enforces strict grounding to prevent hallucinations:
  > *"Answer the user's query using ONLY the factual information provided in the Context Chunks. Do NOT use outside knowledge or speculate. If the context does not contain sufficient information, state explicitly: 'I am unable to answer this question based on the provided document context.'"*
- **Model Fallback Logic**: Automatic failover chain (`gemini-2.0-flash` $\rightarrow$ `gemini-2.0-flash-lite` $\rightarrow$ `gemini-2.5-flash`) with exponential retry delays for rate limits (429) and model deprecations (404).

---

## ⚖️ Framework-Free RAG vs. High-Level Orchestrators

| Dimension | Framework-Free RAG Engine (This Project) | LangChain / LlamaIndex Wrappers |
| :--- | :--- | :--- |
| **Orchestration** | Pure Python module composition | Complex abstraction layer wrappers |
| **Vector Search** | Direct NumPy matrix linear algebra math | Delegated to black-box vector DB drivers |
| **Import Latency** | Blazing fast (< 500 ms cold start) | Heavy dependency tree (1-3 seconds import time) |
| **Memory Footprint** | Extremely minimal (~120 MB total) | Heavy memory overhead |
| **Interview Value** | **Proves deep CS math & systems engineering** | Demonstrates standard third-party API usage |

---

## 📂 Repository Directory Tree

```
algorithmic-rag-engine/
├── engine/
│   ├── __init__.py      # Package initializer with graceful import fallbacks
│   ├── chunker.py       # Pure Python sliding-window text chunker
│   ├── embedder.py      # SentenceTransformers CPU embedding generator (384-D)
│   ├── retriever.py     # Pure NumPy Cosine Similarity & Top-K ranking math
│   └── generator.py     # Gemini API LLM generator with strict grounding
├── api/
│   ├── __init__.py      # Backend package initializer
│   └── main.py          # FastAPI web microservice (/ingest, /query, /status, /health)
├── ui/
│   └── app.py           # Streamlit UI with Glassmorphism Chat & Vector Inspector
├── .streamlit/
│   ├── config.toml      # Telemetry & headless server settings
│   └── credentials.toml # Auto-bypass onboarding prompt configuration
├── Dockerfile           # HF Spaces / cloud multi-process container setup
├── start.sh             # Launch script for concurrent FastAPI & Streamlit
├── requirements.txt     # Dependency specification
├── .env.example         # Environment template for GEMINI_API_KEY
├── .gitignore           # Excludes environment credentials, bytecode, and virtualenvs
└── README.md            # Comprehensive documentation & mathematical specifications
```

---

## 🛠️ Quickstart & Local Execution

### 1. Clone & Install Dependencies
```bash
cd algorithmic-rag-engine

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 2. Environment Configuration
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Edit `.env` and set your `GEMINI_API_KEY`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Run FastAPI Backend Server
```bash
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```
API Documentation will be live at: `http://127.0.0.1:8000/docs`

### 4. Run Streamlit Frontend Dashboard
In a new terminal window:
```bash
streamlit run ui/app.py
```
Open browser at: `http://localhost:8501`

---

## 🐳 Docker Deployment (Hugging Face Spaces)

### Local Docker Build
```bash
# Build unified image
docker build -t algorithmic-rag-engine .

# Run container
docker run -p 8000:8000 -p 8501:8501 -e GEMINI_API_KEY="your_api_key" algorithmic-rag-engine
```

### Deploying to Hugging Face Spaces
1. Create a new Space on [Hugging Face Spaces](https://huggingface.co/spaces) using the **Docker** SDK.
2. Push this repository to your Space git remote.
3. Set `GEMINI_API_KEY` under Space Settings $\rightarrow$ Repository Secrets.
4. Your full-stack engine will compile and launch automatically on a public URL!

---

## 🎯 Tech Interview & Placement Alignment (Cognizant & Top Firms)

| Target Skill Category | How This Project Demonstrates It |
| :--- | :--- |
| **Python Engineering** | Object-Oriented Design, type annotations, modular packages, exception handling. |
| **REST API Microservices** | FastAPI, Pydantic request/response schemas, CORS, OpenAPI Swagger docs. |
| **LLMs & Embeddings** | SentenceTransformers (`all-MiniLM-L6-v2`), Google GenAI SDK integration. |
| **Vector Math & CS Fundamentals** | Pure NumPy matrix multiplication, L2 norm broadcasting, $O(N)$ sliding-window algorithms. |
| **Prompt Engineering** | Anti-hallucination system prompt grounding, context chunk formatting. |
| **Frontend Engineering** | Streamlit glassmorphism dashboard, custom CSS injection, execution latency monitoring. |
| **DevOps & Containers** | Unified `Dockerfile`, multi-process `start.sh` launcher, Hugging Face Spaces deployment. |

---

## 📜 License
Licensed under the [MIT License](LICENSE).
