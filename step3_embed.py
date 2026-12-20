import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

CHUNKS_FILE = Path("chunks.json")
EMBEDDINGS_FILE = Path("embeddings.npy")
META_FILE = Path("embeddings_meta.json")

# Swap this later (e.g., "BAAI/bge-m3" or "Qwen/Qwen3-Embedding-0.6B")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def inspect_tokenization(model: SentenceTransformer, chunks: list[dict]) -> None:
    """Flag chunks that exceed max_seq_length or contain [UNK] tokens."""
    tokenizer = model.tokenizer
    max_len = model.max_seq_length
    unk_id = tokenizer.unk_token_id

    truncated: list[tuple[str, int]] = []
    unk_hits: list[tuple[str, int, list[str]]] = []

    for chunk in chunks:
        text = chunk["text"]
        token_ids = tokenizer.encode(
            text, add_special_tokens=True, truncation=False
        )
        if max_len and len(token_ids) > max_len:
            truncated.append((chunk["id"], len(token_ids)))

        if unk_id is not None:
            unk_count = token_ids.count(unk_id)
            if unk_count > 0:
                bad_words = []
                for word in text.split():
                    ids = tokenizer.encode(word, add_special_tokens=False)
                    if unk_id in ids and word not in bad_words:
                        bad_words.append(word)
                    if len(bad_words) >= 6:
                        break
                unk_hits.append((chunk["id"], unk_count, bad_words))

    print(f"\n--- Tokenizer Check (max_seq_length={max_len}) ---")
    if truncated:
        print(f"Truncated chunks ({len(truncated)}):")
        for cid, n_tok in truncated:
            print(f"  ! {cid}: {n_tok} tokens -> cut at {max_len}")
    else:
        print("Truncated chunks: 0")

    if unk_hits:
        print(f"Chunks with [UNK] tokens ({len(unk_hits)}):")
        for cid, count, examples in unk_hits:
            print(f"  ! {cid}: {count} [UNK] (e.g., {examples})")
    else:
        print("Chunks with [UNK] tokens: 0")


def main() -> None:
    chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    texts = [c["text"] for c in chunks]
    print(f"Loaded {len(chunks)} chunks from {CHUNKS_FILE}")

    print(f"Loading model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)
    inspect_tokenization(model, chunks)

    print("\nEncoding chunks on local device...")
    # Explicit normalization guarantees unit-length vectors across models
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True,
    ).astype(np.float32)

    dim = embeddings.shape[1]
    assert embeddings.shape == (len(chunks), dim)
    norms = np.linalg.norm(embeddings, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-5), f"Unexpected norms: {norms[:5]}"

    np.save(EMBEDDINGS_FILE, embeddings)
    meta = {
        "model_name": MODEL_NAME,
        "num_chunks": len(chunks),
        "dim": int(dim),
        "dtype": str(embeddings.dtype),
        "max_seq_length": model.max_seq_length,
        "normalized": True,
        "chunks_file": str(CHUNKS_FILE),
    }
    META_FILE.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    kb = EMBEDDINGS_FILE.stat().st_size / 1024
    print(f"\nSaved {EMBEDDINGS_FILE} -> shape={embeddings.shape}, "
          f"dtype={embeddings.dtype}, size={kb:.1f} KB")
    print(f"Saved {META_FILE}")
    print(f"Vector norm check -> min={norms.min():.6f}, max={norms.max():.6f}")


if __name__ == "__main__":
    main()