"""
Streamlit Frontend Application (ui/app.py)
------------------------------------------
Next-Gen Modern UI for Framework-Free Algorithmic RAG Engine.

Design Aesthetic:
- Main Page Ingestion Panel + Sidebar Ingestion Panel (Dual Access for Max Usability)
- Fonts: Plus Jakarta Sans (Headings & Body), JetBrains Mono (Math & Vectors)
- Color Palette: Deep Obsidian (#0B0F19), Electric Cyan (#00F2FE), Indigo (#6366F1), Emerald (#10B981)
"""

import os
import time
import requests
import streamlit as st
from dotenv import load_dotenv

# Automatically load environment variables
load_dotenv()

# Page Config
st.set_page_config(
    page_title="Algorithmic RAG Engine",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# Modern CSS Design System
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');

    :root {
        --bg-obsidian: #0B0F19;
        --sidebar-bg: #0F172A;
        --card-bg: rgba(17, 24, 39, 0.75);
        --cyan-glow: #00F2FE;
        --indigo-accent: #6366F1;
        --emerald-accent: #10B981;
        --text-primary: #F8FAFC;
        --text-muted: #94A3B8;
    }

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: var(--bg-obsidian);
        color: var(--text-primary);
    }

    .stApp {
        background: radial-gradient(circle at 50% 0%, rgba(99, 102, 241, 0.08) 0%, rgba(11, 15, 25, 1) 70%);
    }

    /* Prominent Main Page Ingestion Card */
    .main-ingest-card {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 18px;
        padding: 1.5rem 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }

    .ingest-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-bottom: 0.4rem;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    /* Hero Banner */
    .hero-container {
        background: rgba(17, 24, 39, 0.5);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 1.8rem 2.2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
        position: relative;
        overflow: hidden;
    }

    .hero-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 3px;
        background: linear-gradient(90deg, #00F2FE 0%, #4FACFE 50%, #6366F1 100%);
    }

    .hero-title-text {
        font-size: 2.3rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        background: linear-gradient(135deg, #00F2FE 0%, #38BDF8 40%, #A855F7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.2;
    }

    .hero-subtitle-text {
        color: var(--text-muted);
        font-size: 0.98rem;
        font-weight: 400;
        margin-top: 0.4rem;
    }

    /* Stat Cards */
    .stat-card {
        background: rgba(15, 23, 42, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.1rem 1.4rem;
        transition: all 0.25s ease;
    }

    .stat-card:hover {
        transform: translateY(-2px);
        border-color: rgba(0, 242, 254, 0.4);
    }

    .stat-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.3rem;
    }

    .stat-value {
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--text-primary);
    }

    .stat-value-highlight {
        color: #38BDF8;
        font-family: 'JetBrains Mono', monospace;
    }

    /* Math Formula Box */
    .math-formula-box {
        background: rgba(15, 23, 42, 0.9);
        border: 1px solid rgba(0, 242, 254, 0.25);
        border-radius: 12px;
        padding: 12px 18px;
        font-family: 'JetBrains Mono', monospace;
        color: #38BDF8;
        font-size: 0.88rem;
        margin-bottom: 14px;
    }

    /* Chunk Cards */
    .chunk-item-card {
        background: rgba(11, 15, 25, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-left: 4px solid #00F2FE;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 14px;
    }

    .chunk-header-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        padding-bottom: 6px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    }

    .score-badge {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(5, 150, 105, 0.2) 100%);
        border: 1px solid rgba(16, 185, 129, 0.4);
        color: #34D399;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 20px;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: var(--sidebar-bg) !important;
        border-right: 1px solid rgba(56, 189, 248, 0.25) !important;
    }

    section[data-testid="stSidebar"] label, 
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] div {
        color: #F8FAFC !important;
    }

    header {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


DEFAULT_API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


if "messages" not in st.session_state:
    st.session_state.messages = []
if "ingested_doc_name" not in st.session_state:
    st.session_state.ingested_doc_name = None
if "doc_stats" not in st.session_state:
    st.session_state.doc_stats = {
        "total_chunks": 0,
        "matrix_shape": "(0, 384)",
        "vector_dim": 384,
        "latency_ms": 0.0
    }


# Helper Function to Ingest Document
def run_ingest(api_url_input, file_obj, text_str, doc_label, c_size, ovlp):
    try:
        if file_obj is not None:
            files = {"file": (file_obj.name, file_obj.getvalue(), "text/plain")}
            data = {"chunk_size": c_size, "overlap": ovlp}
            res = requests.post(f"{api_url_input}/ingest/file", files=files, data=data, timeout=180)
        elif text_str and text_str.strip():
            payload = {
                "text": text_str,
                "document_name": doc_label or "Pasted Document",
                "chunk_size": c_size,
                "overlap": ovlp
            }
            res = requests.post(f"{api_url_input}/ingest", json=payload, timeout=180)
        else:
            st.error("Please upload a .txt file or paste raw text content.")
            return None

        if res and res.status_code == 200:
            data = res.json()
            st.session_state.ingested_doc_name = data.get("document_name")
            st.session_state.doc_stats = {
                "total_chunks": data.get("total_chunks"),
                "matrix_shape": f"{data.get('matrix_shape')}",
                "vector_dim": data.get("vector_dim", 384),
                "latency_ms": data.get("ingestion_latency_ms")
            }
            st.success(f"🎉 Ingested **{data.get('total_chunks')}** chunks in **{data.get('ingestion_latency_ms')} ms**!")
            return data
        elif res:
            st.error(f"Ingestion Failed ({res.status_code}): {res.text}")
    except Exception as e:
        st.error(f"Could not reach FastAPI backend at {api_url_input}: {e}")
    return None


# -----------------------------------------------------------------------------
# Sidebar Controls
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 1.2rem; background: rgba(30, 41, 59, 0.6); padding: 12px; border-radius: 12px; border: 1px solid rgba(56, 189, 248, 0.2);">
        <span style="font-size: 2rem;">⚡</span>
        <div>
            <div style="font-weight: 800; font-size: 1.05rem; color: #F8FAFC;">Engine Controls</div>
            <div style="font-size: 0.75rem; color: #38BDF8;">Framework-Free RAG v1.0</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    api_url = st.text_input("FastAPI Server URL", value=DEFAULT_API_URL)

    env_has_key = bool(os.getenv("GEMINI_API_KEY"))
    gemini_key = st.text_input(
        "Gemini API Key (Optional)",
        value="",
        type="password",
        placeholder="Using .env Key" if env_has_key else "Paste API Key",
        help="Optional API key override."
    )

    st.markdown("<hr style='border-color: rgba(56, 189, 248, 0.2); margin: 1rem 0;'/>", unsafe_allow_html=True)
    st.markdown("<h3 style='color: #F8FAFC; font-size: 1rem;'>📁 Sidebar Ingestion</h3>", unsafe_allow_html=True)

    sb_uploaded_file = st.file_uploader("Upload .txt file", type=["txt"], key="sb_file")
    sb_pasted_text = st.text_area("Or Paste text here", height=100, key="sb_text")

    chunk_size = st.slider("Chunk Size (Words)", min_value=50, max_value=500, value=200, step=10, key="sb_cs")
    overlap = st.slider("Chunk Overlap (Words)", min_value=0, max_value=100, value=50, step=5, key="sb_ov")
    top_k = st.slider("Top-K Context Chunks", min_value=1, max_value=10, value=3, step=1, key="sb_tk")

    if st.button("⚡ Ingest Document", type="primary", use_container_width=True, key="sb_ingest_btn"):
        with st.spinner("Ingesting..."):
            run_ingest(api_url, sb_uploaded_file, sb_pasted_text, "Uploaded Document", chunk_size, overlap)


# -----------------------------------------------------------------------------
# Main Header Banner & Live Metric Cards
# -----------------------------------------------------------------------------
st.markdown("""
<div class="hero-container">
    <div class="hero-title-text">⚡ Framework-Free Algorithmic RAG Engine</div>
    <div class="hero-subtitle-text">
        Built from scratch using Python, Pure NumPy Vector Math <code>(Cosine Sim)</code>, SentenceTransformers CPU embeddings, FastAPI, and Google Gemini API.
    </div>
</div>
""", unsafe_allow_html=True)

# Metric Grid
col1, col2, col3, col4 = st.columns(4)

with col1:
    doc_display = st.session_state.ingested_doc_name or "None"
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">Active Document</div>
        <div class="stat-value" style="color: #38BDF8; font-size: 1.15rem;">📄 {doc_display}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    chunk_count = st.session_state.doc_stats.get("total_chunks", 0)
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">Total Chunks (M)</div>
        <div class="stat-value">🧩 {chunk_count}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    shape_val = st.session_state.doc_stats.get("matrix_shape", "(0, 384)")
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">NumPy Matrix Shape</div>
        <div class="stat-value stat-value-highlight">{shape_val}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-label">Embedding Model</div>
        <div class="stat-value" style="color: #34D399; font-size: 1.05rem;">🧠 all-MiniLM-L6-v2</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br/>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# MAIN PAGE DOCUMENT INGESTION PANEL (DIRECT ACCESS)
# -----------------------------------------------------------------------------
with st.expander("📄 **STEP 1: Upload or Paste Your Document Here** (Click to Open)", expanded=(st.session_state.ingested_doc_name is None)):
    st.markdown("""
    <div class="main-ingest-card">
        <div class="ingest-title">📝 Document Input Panel</div>
        <p style="color: #94A3B8; font-size: 0.9rem; margin-bottom: 1.2rem;">
            Paste your raw text document below or upload a plain text <code>.txt</code> file to build the NumPy Vector Matrix.
        </p>
    </div>
    """, unsafe_allow_html=True)

    main_tab_paste, main_tab_upload = st.tabs(["📝 Paste Text Content", "📁 Upload .txt File"])

    main_pasted_text = ""
    main_uploaded_file = None

    with main_tab_paste:
        main_pasted_text = st.text_area(
            "Paste raw document text here:",
            height=160,
            placeholder="Paste text here... (e.g. articles, technical documentation, notes)",
            key="main_text_input"
        )

    with main_tab_upload:
        main_uploaded_file = st.file_uploader(
            "Upload plaintext file (.txt)",
            type=["txt"],
            key="main_file_input"
        )

    col_cs, col_ov, col_btn = st.columns([1, 1, 1])

    with col_cs:
        m_chunk_size = st.slider("Chunk Size (Words)", 50, 500, 200, 10, key="m_cs")
    with col_ov:
        m_overlap = st.slider("Chunk Overlap (Words)", 0, 100, 50, 5, key="m_ov")
    with col_btn:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        main_ingest_click = st.button("⚡ Ingest & Build Vector Matrix", type="primary", use_container_width=True, key="main_ingest_btn")

    if main_ingest_click:
        with st.spinner("Chunking text & computing 384-D vector embeddings..."):
            run_ingest(api_url, main_uploaded_file, main_pasted_text, "Pasted Document", m_chunk_size, m_overlap)


st.markdown("<br/>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Conversation History Render Loop
# -----------------------------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if "reasoning" in msg and msg["reasoning"]:
            r = msg["reasoning"]
            with st.expander("🔍 Algorithmic Reasoning & Vector Context"):
                st.markdown(f"""
                <div class="math-formula-box">
                    📐 <b>Cosine Similarity Formula</b>: <code>Cosine(A, B) = (A · B) / (||A||₂ × ||B||₂)</code><br/>
                    ⏱️ <b>Retrieval Latency</b>: <code>{r.get('retrieval_latency_ms')} ms</code> | 
                    ⏱️ <b>LLM Generation Latency</b>: <code>{r.get('generation_latency_ms')} ms</code> | 
                    ⏱️ <b>Total Latency</b>: <code>{r.get('total_latency_ms')} ms</code>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("#### Matched Top-K Text Chunks:")
                for chunk in r.get("retrieved_chunks", []):
                    score_pct = chunk["similarity_score"] * 100.0
                    st.markdown(f"""
                    <div class="chunk-item-card">
                        <div class="chunk-header-row">
                            <span class="chunk-rank-tag">Rank #{chunk['rank']} | Chunk ID: {chunk['chunk_id']}</span>
                            <span class="score-badge">Cosine Score: {chunk['similarity_score']:.4f} ({score_pct:.2f}%)</span>
                        </div>
                        <div class="chunk-content-text">{chunk['chunk_text']}</div>
                    </div>
                    """, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# User Chat Prompt Handler
# -----------------------------------------------------------------------------
if prompt := st.chat_input("Ask a question about the ingested document..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        if not st.session_state.ingested_doc_name:
            warn_msg = "⚠️ Please paste or upload your document in **STEP 1** above and click **⚡ Ingest & Build Vector Matrix** before asking questions."
            st.warning(warn_msg)
            st.session_state.messages.append({"role": "assistant", "content": warn_msg})
        else:
            with st.spinner("Vectorizing query & computing NumPy Cosine Similarity matrix search..."):
                try:
                    payload = {
                        "query": prompt,
                        "top_k": top_k if 'top_k' in locals() else 3,
                        "api_key": gemini_key.strip() if 'gemini_key' in locals() and gemini_key.strip() else None
                    }
                    res = requests.post(f"{api_url}/query", json=payload, timeout=120)

                    if res.status_code == 200:
                        data = res.json()
                        answer = data.get("answer", "")
                        st.write(answer)

                        reasoning_data = {
                            "retrieval_latency_ms": data.get("retrieval_latency_ms"),
                            "generation_latency_ms": data.get("generation_latency_ms"),
                            "total_latency_ms": data.get("total_latency_ms"),
                            "retrieved_chunks": data.get("retrieved_chunks", [])
                        }

                        with st.expander("🔍 Algorithmic Reasoning & Vector Context"):
                            st.markdown(f"""
                            <div class="math-formula-box">
                                📐 <b>Cosine Similarity Formula</b>: <code>Cosine(A, B) = (A · B) / (||A||₂ × ||B||₂)</code><br/>
                                ⏱️ <b>Retrieval Latency</b>: <code>{data.get('retrieval_latency_ms')} ms</code> | 
                                ⏱️ <b>LLM Generation Latency</b>: <code>{data.get('generation_latency_ms')} ms</code> | 
                                ⏱️ <b>Total Latency</b>: <code>{data.get('total_latency_ms')} ms</code>
                            </div>
                            """, unsafe_allow_html=True)

                            st.markdown("#### Matched Top-K Text Chunks:")
                            for chunk in data.get("retrieved_chunks", []):
                                score_pct = chunk["similarity_score"] * 100.0
                                st.markdown(f"""
                                <div class="chunk-item-card">
                                    <div class="chunk-header-row">
                                        <span class="chunk-rank-tag">Rank #{chunk['rank']} | Chunk ID: {chunk['chunk_id']}</span>
                                        <span class="score-badge">Cosine Score: {chunk['similarity_score']:.4f} ({score_pct:.2f}%)</span>
                                    </div>
                                    <div class="chunk-content-text">{chunk['chunk_text']}</div>
                                </div>
                                """, unsafe_allow_html=True)

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer,
                            "reasoning": reasoning_data
                        })

                    else:
                        st.error(f"API Error ({res.status_code}): {res.text}")

                except Exception as e:
                    st.error(f"Could not reach FastAPI backend server: {e}")
