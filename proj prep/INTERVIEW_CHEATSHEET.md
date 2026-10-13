# Algorithmic RAG Engine: 20-Minute Interview Handbook

Every fact below was checked against the source code. Where the README or docstrings disagree with the code, the code wins and the gap is flagged with ⚠️.

---

## 1. The 60-second pitch (memorize this)

> "I built a RAG system from scratch without LangChain or a vector DB, to understand the internals. A document is split into overlapping 200-word chunks by my own sliding-window chunker. Each chunk is embedded locally on CPU with all-MiniLM-L6-v2 into a 384-dimensional vector, and the vectors are stored as one NumPy matrix in memory. At query time I embed the question and compute cosine similarity against all chunks with vectorized NumPy. I take the top-k chunks and put them into a strict grounding prompt for Gemini, so the model answers from retrieved text instead of acting as the retrieval system. It's exposed through FastAPI, with a Streamlit UI on top."

---

## 2. Architecture in one picture

```
INGEST   text ──► SlidingWindowChunker ──► LocalEmbedder (MiniLM, CPU) ──► (M×384) float32 matrix + chunk list
                  (200 words, 50 overlap)                                  (in-memory, global store)

QUERY    question ──► embed (384,) ──► cosine vs all M rows ──► argsort ──► top-k chunks
                                                                              │
                                        answer ◄── Gemini ◄── grounding prompt (chunks + scores)
```

| File | Job |
|---|---|
| `engine/chunker.py` | Word-based sliding window, O(N) |
| `engine/embedder.py` | Singleton SentenceTransformer, CPU, returns float32 |
| `engine/retriever.py` | Cosine similarity with NumPy, top-k |
| `engine/generator.py` | Prompt building and Gemini call, with model fallback |
| `api/main.py` | FastAPI: `/ingest`, `/ingest/file`, `/query`, `/status`, `/health`; startup pre-warm |
| `ui/app.py` | Streamlit client that calls the API over HTTP |

---

## 3. Key facts

**Chunker**
- The text is split on whitespace into words.
- The window is 200 words and the overlap is 50, so the step is 150.
- Ingesting N words takes O(N).
- Overlap must be less than chunk_size.
- A text shorter than one window becomes a single chunk.
- Splitting on words means the chunker never cuts a word in half.
- The limit is that a word count is not a token count. MiniLM truncates input at 256 tokens, so a 200-word chunk usually fits, but not always.

**Embedder**
- The model is all-MiniLM-L6-v2. Output is 384 dimensions, float32, and it runs on CPU.
- It is a singleton, so the ~90 MB of weights load once.
- `normalize_embeddings=False` is on purpose. Normalization happens inside the cosine calculation.

**Retriever**

```
scores = (D · q) / (||D||_row * ||q|| + 1e-9), then clipped to [-1, 1]
```

- The dot product is O(M·D). The norms are O(M·D). The sort is O(M log M).
- The search is exact (brute force). It is not approximate (ANN).
- The epsilon `1e-9` prevents division by zero.

**Generator**
- The prompt tells Gemini to use only the context chunks. If the context is insufficient, it must reply "I am unable to answer this question based on the provided document context."
- Temperature is 0.2 and max output is 1024 tokens.
- On a 404 it tries the next model in a fallback list. On a 429 it sleeps 2 seconds and tries the next model.

**API**
- A startup hook (`@app.on_event("startup")`) loads the embedder before the first request.
- `/query` returns per-stage latency: retrieval, generation and total.
- The vector store is one global in-memory object. Each ingest replaces the previous document.

**Numbers (be careful)**
- 384 dimensions, 200-word chunks and 50-word overlap are code-verified.
- 1.5 KB per vector is calculated (384 × 4 bytes).
- ⚠️ "<500 ms cold start" and "~120 MB" appear only in the README. I didn't measure them, so I don't use them on the resume. If asked, say: "Those are rough estimates from the README. I didn't benchmark them."

---

## 4. Known limitations (say them before they ask)

1. Everything is in memory and lost on restart. There is no persistence.
2. Single document: a new ingest overwrites the old one.
3. Brute-force search costs O(M) per query. It is fine for thousands of chunks. For millions I would move to FAISS or HNSW.
4. The global store has no lock, so concurrent ingest and query calls can race.
5. Only `.txt` files are supported.
6. Grounding is prompt-level only. It reduces hallucination but doesn't eliminate it.
7. There are no automated tests and no retrieval-quality evaluation.
8. CORS allows all origins (`*`), and an API key can be passed in the request body. Both are fine for a demo, not for production.
9. ⚠️ The retriever docstring says top-k is O(M log K) via `argpartition`. The code uses a full `argsort`, which is O(M log M).

---

## 5. Likely questions and answers

### Concept and design

**Q: What is RAG, and why use it?**
An LLM only knows its training data and can invent answers. RAG retrieves relevant text from your own documents first, then gives it to the LLM as context. The model answers from that text, which gives fresher and more checkable answers, without retraining.

**Q: Why build without LangChain or a vector database?**
To learn what happens inside RAG: chunking, embedding, similarity and prompt assembly. Each step here is about 50 lines I can fully explain. I'm not saying it beats those tools. For production I'd use a real vector store.

**Q: Walk me through what happens when a user asks a question.**
Embed the query into a 384-d vector. Compute cosine similarity against the whole matrix. Take the top-k chunks. Build a prompt with the chunks and their scores. Call Gemini. Return the answer plus the chunks and per-stage latency.

### Chunking

**Q: Why overlap?**
A fact can sit on a chunk boundary. Overlap makes sure it appears in full in at least one chunk. The cost is about 33% more chunks (step 150 for a 200-word window), so more embeddings and more storage.

**Q: Why words and not tokens or sentences?**
Words were the simplest thing that never cuts a word in half. The downside is that word count only approximates token count, and I ignore sentence and paragraph structure. Better options are token-based windows, or a recursive splitter that respects paragraphs and sentences.

**Q: What is the complexity?**
O(N) in the number of words. One split, then a loop that does O(chunk_size) work per chunk, over about N/step chunks.

### Embeddings

**Q: Why all-MiniLM-L6-v2?**
It is small (~90 MB), fast on CPU, gives 384-d vectors, and is free with no API call. That keeps the data local and cheap. The trade-off is lower quality than larger embedding models.

**Q: What does a 384-d vector mean?**
The model maps text into a 384-number vector where similar meaning lands close in direction. So "car" and "automobile" get similar vectors even though the words differ. That is why it beats keyword search for many queries.

**Q: How much memory do vectors take?**
384 × 4 bytes = ~1.5 KB each. 100k chunks would be about 150 MB. That is a calculation, not a benchmark.

### Retrieval

**Q: Explain cosine similarity and why you chose it.**
It is the cosine of the angle between two vectors: (A·B) / (‖A‖‖B‖). It measures direction, not length, so a long and a short text about the same topic still match. The result is in [-1, 1].

**Q: What is the complexity of retrieval?**
O(M·D) for the dot products and norms, plus O(M log M) for the full sort. M is the number of chunks and D is 384. The docstring claims O(M log K), but the code uses `argsort`. `np.argpartition` would make top-k selection O(M).

**Q: Can I make it faster?**
Yes, in three ways:
1. Normalize vectors once at ingest so cosine becomes a plain dot product. That removes per-query norm computation.
2. Use `argpartition` for top-k.
3. Use an ANN index (FAISS or HNSW) once M gets large.

**Q: Why is exact search acceptable here?**
The corpus is one document, so M is in the hundreds or thousands. A vectorized NumPy pass is fast enough and returns exact results. ANN trades some accuracy for speed and only pays off at much larger M.

**Q: What would you change to scale this?**
- Persist vectors and metadata in a vector DB (pgvector, Qdrant, or FAISS on disk).
- Use ANN indexing.
- Support multiple documents and users, with per-tenant collections.
- Add a lock or queue around ingestion.
- Batch embedding jobs.

### Generation

**Q: How do you reduce hallucination?**
The prompt says to answer only from the provided chunks and to give a fixed refusal message if the context is insufficient. I also use low temperature (0.2), and the UI shows the retrieved chunks so a user can check the answer. This reduces hallucination but does not remove it. Nothing verifies that the answer matches the context.

**Q: What if retrieval returns bad chunks?**
The answer will be bad or a refusal. RAG quality depends heavily on retrieval. I don't have an evaluation set. Next steps would be measuring recall@k on labeled question-and-chunk pairs, a similarity threshold, and reranking.

**Q: Explain the Gemini fallback.**
I keep an ordered list of models. A 404 (model missing or deprecated) moves to the next model. A 429 (rate limit) waits 2 seconds, then moves to the next. Other errors return immediately. The weakness is worst-case latency across several models with sleeps, and no exponential backoff.

### Backend and performance

**Q: What does startup pre-warming do?**
Loading a transformer takes noticeable time. Without pre-warming, the first ingest or query pays that cost. The startup hook loads the model when the server starts, so the first request is served with the model already loaded. The Dockerfile also downloads the weights at build time, so container start doesn't need a network fetch. I did not benchmark the gain.

**Q: Why is LocalEmbedder a singleton?**
Loading the model twice would double the memory and repeat the slow load. A single shared instance is loaded once and reused for ingest and query.

**Q: How would this behave under concurrent users?**
Poorly. One global store means users overwrite each other's document. Ingest and query run in a thread pool with no locking, so a query during an ingest could see a mismatched chunk list and matrix. The fix is a per-session store keyed by ID plus locking, or an external store.

**Q: How do you handle latency?**
`/query` measures retrieval and generation separately with `time.perf_counter()`. In practice generation (a network call to Gemini) dominates, and the NumPy search is tiny. That told me where optimization would matter.

**Q: How would you test this?**
- Unit tests for the chunker (empty text, short text, exact-multiple lengths, overlap validation).
- Cosine tests against known vectors, and a comparison with `sklearn.metrics.pairwise.cosine_similarity`.
- API tests with FastAPI's TestClient and a mocked Gemini client.
- A retrieval-quality test set.

### Honest-answer traps

**Q: Your resume mentions cold-start or memory numbers. How did you measure them?**
This is for anyone who saw a version with those numbers. I did not benchmark them, and they come from README estimates. I removed them from the resume. I can measure them properly with `time` around model load and `tracemalloc` or RSS.

**Q: Isn't building from scratch just reinventing the wheel?**
For production, yes, and I'd use a vector DB. The goal here was to understand the mechanics. That makes me better at debugging and tuning RAG systems built on libraries.

**Q: What's the weakest part of the project?**
Say it first: no persistence, no concurrency safety, no evaluation of retrieval quality, and no tests. Then say what you'd do next, in that order.

---

## 6. If you have 5 minutes left

- Say the pitch out loud twice.
- Practice the complexity answers: chunking O(N), retrieval O(M·D) plus O(M log M) sort.
- Rehearse the limitations list (Section 4). Owning the limitations reads as maturity.
- Remember: 384 dimensions, 200/50 chunking, 1.5 KB per vector (calculated), no benchmarks.
