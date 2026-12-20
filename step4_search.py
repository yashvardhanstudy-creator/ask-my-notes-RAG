import json
import sys
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

EMBEDDINGS_FILE = Path("embeddings.npy")
META_FILE = Path("embeddings_meta.json")
TOP_K = 3

# 5 in-scope queries + 1 out-of-scope check to inspect retrieval behavior
TEST_QUERIES = [
    (
        "Concept (primitive root)",
        "When is a number called a primitive root modulo n?",
        "Discrete_Logarithmic_Problem.md::0",
    ),
    (
        "Concept (ECC motivation)",
        "Why does ECC use smaller key sizes than RSA and Diffie-Hellman?",
        "Elliptic_Curve_Cryptography_(ECC).md::0 or ::1",
    ),
    (
        "Formula condition",
        "What condition ensures an elliptic curve is non-singular and forms a group?",
        "Elliptic_Curve_Cryptography_(ECC).md::7",
    ),
    (
        "Truncated-tail test (::5 ends with 4900 balls)",
        "How many balls can be arranged as both a square pyramid of height 24 and a 70 by 70 square array?",
        "Elliptic_Curve_Cryptography_(ECC).md::5",
    ),
    (
        "Table lookup (hardest for dense vectors)",
        "What is log_{14,19}(7)?",
        "Discrete_Logarithmic_Problem.md::7 (answer: 6)",
    ),
    (
        "Out-of-scope check (should score low)",
        "What is the block size of AES-256?",
        "NONE (not in notes)",
    ),
]


def l2_normalize(vectors: np.ndarray) -> np.ndarray:
    """Safely scale row vector(s) to unit L2 length."""
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    norms = np.maximum(norms, 1e-12)
    return (vectors / norms).astype(np.float32)


def search(
    embeddings: np.ndarray,
    query_vec: np.ndarray,
    top_k: int = TOP_K,
) -> tuple[np.ndarray, np.ndarray]:
    """Return top-k chunk indices and cosine similarity scores (descending)."""
    if query_vec.ndim == 2:
        query_vec = query_vec[0]
    q_unit = l2_normalize(query_vec)

    # Single matrix-vector dot product == cosine similarity for unit vectors
    scores = embeddings @ q_unit
    k = min(top_k, len(scores))
    top_indices = np.argsort(scores)[::-1][:k]
    return top_indices, scores[top_indices]


def print_results(
    label: str,
    query: str,
    expected: str | None,
    indices: np.ndarray,
    scores: np.ndarray,
    chunks: list[dict],
) -> None:
    print("\n" + "=" * 78)
    print(f"[{label}] Query: {query}")
    if expected:
        print(f"Expected: {expected}")
    print("-" * 78)

    for rank, (idx, score) in enumerate(zip(indices, scores), start=1):
        chunk = chunks[int(idx)]
        # Skip the repeated [breadcrumb] line for cleaner preview readability
        body = chunk["text"].split("\n", 1)[1] if "\n" in chunk["text"] else chunk["text"]
        preview = " ".join(body.split())[:200]
        print(
            f"  #{rank}  score={score:+.4f}  |  {chunk['id']} ({chunk['type']})\n"
            f"      section: {chunk['section']}\n"
            f"      preview: {preview}..."
        )


def main() -> None:
    meta = json.loads(META_FILE.read_text(encoding="utf-8"))
    chunks_path = Path(meta["chunks_file"])
    chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
    embeddings = np.load(EMBEDDINGS_FILE).astype(np.float32)

    assert embeddings.shape == (len(chunks), meta["dim"]), (
        f"Shape mismatch: {embeddings.shape} vs ({len(chunks)}, {meta['dim']})"
    )
    embeddings = l2_normalize(embeddings)

    # Load exact model recorded at indexing time so query & chunk spaces match
    print(f"Loading model: {meta['model_name']}")
    model = SentenceTransformer(meta["model_name"])
    print(f"Index ready: {embeddings.shape[0]} chunks, dim={embeddings.shape[1]}")

    # Optional: pass a custom question directly via CLI args
    if len(sys.argv) > 1:
        custom_query = " ".join(sys.argv[1:])
        q_vec = model.encode(
            custom_query, normalize_embeddings=True, convert_to_numpy=True
        ).astype(np.float32)
        indices, scores = search(embeddings, q_vec, top_k=TOP_K)
        print_results("Custom", custom_query, None, indices, scores, chunks)
        return

    for label, query, expected in TEST_QUERIES:
        q_vec = model.encode(
            query, normalize_embeddings=True, convert_to_numpy=True
        ).astype(np.float32)
        indices, scores = search(embeddings, q_vec, top_k=TOP_K)
        print_results(label, query, expected, indices, scores, chunks)


if __name__ == "__main__":
    main()