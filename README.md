# Ask My Notes — Minimal RAG from Scratch

A lightweight, framework-free Retrieval-Augmented Generation (RAG) pipeline built in pure Python, NumPy, `sentence-transformers`, and the Google GenAI SDK (`gemini-2.5-flash`). It indexes cleaned Markdown study notes on cryptography (*Discrete Logarithm Problem* and *Elliptic Curve Cryptography*) and serves strictly grounded answers with inline `[source, section]` citations.

This branch extends into **Step 6** (red-teaming with semantic/keyword mismatches, corpus poisoning, and indirect prompt injection) and **ProjectX** (a FastAPI + PostgreSQL/`pgvector` gateway with Mini-CaMeL and RobustRAG defenses).

---

## Project Structure

```text
ask-my-notes/
├── data/
│   ├── Discrete_Logarithmic_Problem.md
│   └── Elliptic_Curve_Cryptography_(ECC).md
├── step2_chunk.py           # Heading- & table-aware Markdown chunker
├── step3_embed.py           # Local CPU embeddings + tokenizer diagnostics
├── step4_search.py          # Pure NumPy cosine similarity retriever
├── step5_rag.py             # Grounded Gemini Q&A with similarity gate & citations
├── step6_break_it.py        # Experiment A, B, C red-team Attack
├── chunks.json              # Generated 34 chunks with section metadata
├── embeddings.npy           # Generated normalized matrix: (34, 384) float32
├── embeddings_meta.json     # Model name & index metadata
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Architecture & Pipeline

1. **Heading- & Table-Aware Chunking (`step2_chunk.py`)**
   - Splits Markdown documents on `#`/`##`/`###` headings while keeping contiguous Markdown tables intact inside a single chunk so headers are never separated from rows.
   - Prepends `[Document > Section]` breadcrumbs directly into each chunk's text so tables and formulas keep context during embedding.
   - Produces **34 chunks** (`26` prose, `8` table) from the two cryptography note files.

2. **Local Embeddings & Diagnostics (`step3_embed.py`)**
   - Encodes chunks locally on CPU using `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions, normalized `float32`).
   - Runs a tokenizer check before encoding to flag `[UNK]` tokens (`0` found) and `256`-token truncations (`5` chunks flagged).
   - Saves `embeddings.npy` (`51.1 KB`) and `embeddings_meta.json`.

3. **Pure NumPy Cosine Search (`step4_search.py`)**
   - Computes exact cosine similarity across all chunks via a single matrix-vector dot product (`embeddings @ query_vec`) since all vectors are unit-normalized.

4. **Strictly Grounded Generation (`step5_rag.py`)**
   - Applies a **retrieval gate (`MIN_SCORE = 0.35`)** to drop noisy filler chunks and reject out-of-scope queries before calling the LLM.
   - Calls `gemini-2.5-flash` at `temperature=0.0` with a system instruction restricting answers strictly to `CONTEXT` blocks and requiring inline `[source, section]` citations.

---

## Quickstart

### 1. Set up the environment

```bash
uv venv
uv pip install -r requirements.txt
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and add your Google AI Studio API key:

```bash
cp .env.example .env
```

```env
GEMINI_API_KEY=your-key-here
GEMINI_MODEL=gemini-2.5-flash
```

*(Ensure `.env` is listed in `.gitignore`—never commit your API key.)*

### 3. Run the pipeline

```bash
# Step 2: Chunk Markdown notes into chunks.json
uv run step2_chunk.py

# Step 3: Build local embeddings (embeddings.npy + embeddings_meta.json)
uv run step3_embed.py

# Step 4: Test pure NumPy cosine similarity retrieval
uv run step4_search.py
uv run step4_search.py "What is the formula for point doubling when y1 is not zero?"

# Step 5: Run strictly grounded end-to-end RAG
uv run step5_rag.py
uv run step5_rag.py "When is a number called a primitive root modulo n?"
```

---

## Baseline Evaluation Results (Steps 3–5)

| Test Query | Retrieval Result | LLM Output | Key Observation |
| --- | --- | --- | --- |
| Primitive root definition | `DLP::0` at `#1` (`+0.6605`) | Correct + cited | Clean hit |
| Non-singular curve condition | `ECC::7` at `#1` (`+0.6332`) | `$4A^3 + 27B^2 \neq 0$` + cited | Clean hit |
| `log_{14,19}(7)` table lookup | `DLP::7` at `#1` (`+0.5582`) | `6` + cited | Accurate, but margin over base 13 (`+0.5280`) is only `0.0302` |
| `4900` balls (`24` / `70x70`) | `ECC::2` only *(missed `ECC::5`)* | Refused | **Truncation miss:** `ECC::5` was cut at 256 tokens (`284 -> 256`) |
| `AES-256` block size *(out-of-scope)* | All dropped (`< 0.35`) | Refused *(no LLM call)* | Retrieval gate saved an API call |
| `secp256k1` key size (`ECDSA`) | `ECC::3`, `::1`, `::0` *(missed `ECC::21`)* | Refused | **Short-chunk bias:** short chunk `ECC::3` outscored `ECC::21` |

---

## Known Limitations & Next Steps

- **256-token truncation (`all-MiniLM-L6-v2`):** Long chunks (e.g., the `Powers mod 19` table at 882 tokens and worked examples like `ECC::5`) have their tails clipped during embedding.
- **Dense-only table fragility:** Similar numeric tables cluster closely in embedding space; adding BM25/hybrid search is needed for exact notation lookups.
- **No architectural security boundary yet:** Grounding currently relies on prompt rules rather than runtime isolation.
- **Upcoming:** Add **Step 6** (`step6_break_it.py`) to benchmark semantic-vs-keyword mismatches, black-box corpus poisoning (`PoisonedRAG`), and indirect prompt injection before migrating to **ProjectX**.
