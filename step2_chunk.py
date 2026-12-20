import json
import re
from pathlib import Path

DATA_DIR = Path("data")
OUTPUT_FILE = Path("chunks.json")

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
HR_RE = re.compile(r"^[-*_]{3,}\s*$")


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list[str]:
    """Fixed-size sliding-window chunker (baseline & long-prose fallback)."""
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")
    chunks: list[str] = []
    start = 0
    step = chunk_size - overlap
    while start < len(text):
        piece = text[start : start + chunk_size].strip()
        if piece:
            chunks.append(piece)
        start += step
    return chunks


def split_blocks(body: str) -> list[tuple[str, str]]:
    """Group consecutive lines into ('prose', text) or ('table', text) blocks."""
    blocks: list[tuple[str, str]] = []
    buf: list[str] = []
    kind: str | None = None

    def flush() -> None:
        nonlocal kind
        if buf:
            content = "\n".join(buf).strip()
            if content:
                blocks.append((kind or "prose", content))
            buf.clear()
        kind = None

    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or HR_RE.match(stripped):
            flush()
            continue
        is_table = stripped.startswith("|") and "|" in stripped[1:]
        line_kind = "table" if is_table else "prose"
        if kind is not None and line_kind != kind:
            flush()
        kind = line_kind
        buf.append(line)

    flush()
    return blocks


def chunk_markdown(
    text: str,
    source: str,
    chunk_size: int = 700,
    overlap: int = 80,
) -> list[dict]:
    """Heading- and table-aware Markdown chunker."""
    chunks: list[dict] = []
    headings: dict[int, str] = {}
    body_lines: list[str] = []

    def add_chunk(breadcrumb: str, chunk_type: str, content: str) -> None:
        prefix = f"[{breadcrumb}]\n" if breadcrumb else ""
        chunks.append({
            "id": f"{source}::{len(chunks)}",
            "source": source,
            "section": breadcrumb or "Root",
            "type": chunk_type,
            "text": prefix + content,
        })

    def flush_prose_buffer(breadcrumb: str, prose_buf: list[str]) -> None:
        if not prose_buf:
            return
        merged = "\n\n".join(prose_buf).strip()
        prose_buf.clear()
        if not merged:
            return
        if len(merged) <= chunk_size:
            add_chunk(breadcrumb, "prose", merged)
        else:
            for piece in chunk_text(merged, chunk_size=chunk_size, overlap=overlap):
                add_chunk(breadcrumb, "prose_split", piece)

    def emit_section() -> None:
        body = "\n".join(body_lines).strip()
        body_lines.clear()
        if not body:
            return

        breadcrumb = " > ".join(headings[lvl] for lvl in sorted(headings))
        prose_buf: list[str] = []

        for block_kind, content in split_blocks(body):
            if block_kind == "table":
                flush_prose_buffer(breadcrumb, prose_buf)
                add_chunk(breadcrumb, "table", content)
            else:
                candidate = (
                    "\n\n".join(prose_buf + [content]) if prose_buf else content
                )
                if len(candidate) <= chunk_size:
                    prose_buf.append(content)
                else:
                    flush_prose_buffer(breadcrumb, prose_buf)
                    prose_buf.append(content)

        flush_prose_buffer(breadcrumb, prose_buf)

    for line in text.splitlines():
        match = HEADING_RE.match(line)
        if match:
            emit_section()
            level = len(match.group(1))
            headings = {k: v for k, v in headings.items() if k < level}
            headings[level] = match.group(2).strip()
        else:
            body_lines.append(line)

    emit_section()
    return chunks


def main() -> None:
    files = sorted(DATA_DIR.glob("*.md"))
    if not files:
        raise SystemExit(f"No .md files found in {DATA_DIR.resolve()}")

    all_chunks: list[dict] = []
    baseline_count = 0

    for path in files:
        raw = path.read_text(encoding="utf-8")
        baseline_count += len(chunk_text(raw, chunk_size=500, overlap=80))
        all_chunks.extend(chunk_markdown(raw, source=path.name))

    OUTPUT_FILE.write_text(
        json.dumps(all_chunks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Files read: {len(files)}")
    print(f"Baseline fixed-size chunks (500/80): {baseline_count}")
    print(f"Structured Markdown chunks saved to {OUTPUT_FILE}: {len(all_chunks)}")

    # Show first 3 chunks + 1 table chunk for manual inspection
    to_show = all_chunks[:3]
    table_chunk = next((c for c in all_chunks if c["type"] == "table"), None)
    if table_chunk and table_chunk not in to_show:
        to_show.append(table_chunk)

    for chunk in to_show:
        # Rough upper-bound token estimate for math/pipe-heavy Markdown
        est_tokens = len(chunk["text"]) // 3
        print("\n" + "=" * 70)
        print(
            f"ID: {chunk['id']} | type={chunk['type']} | "
            f"{len(chunk['text'])} chars (~{est_tokens} tokens)"
        )
        print(f"Section: {chunk['section']}")
        print("-" * 70)
        print(chunk["text"])


if __name__ == "__main__":
    main()