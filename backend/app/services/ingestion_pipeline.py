from __future__ import annotations

import hashlib
from pathlib import Path


def parse_document(file_path: str) -> str:
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext in {".md", ".txt"}:
        return path.read_text(encoding="utf-8", errors="ignore")

    # Skeleton behavior:
    # Replace placeholders with production-grade parsers (PyMuPDF/python-docx).
    if ext == ".pdf":
        return f"[PDF placeholder parser] filename={path.name}"
    if ext == ".docx":
        return f"[DOCX placeholder parser] filename={path.name}"
    return f"[Unsupported parser fallback] filename={path.name}"


def chunk_text(text: str, *, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    if not text:
        return [""]
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks: list[str] = []
    start = 0
    step = chunk_size - overlap
    while start < len(text):
        chunks.append(text[start : start + chunk_size])
        start += step
    return chunks


def embed_text(text: str) -> list[float]:
    # Deterministic lightweight placeholder embedding for skeleton.
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    values = []
    for i in range(0, 16, 2):
        num = int.from_bytes(digest[i : i + 2], byteorder="big", signed=False)
        values.append(round(num / 65535.0, 6))
    return values


def build_chunks_for_index(
    *,
    document_id: str,
    group_id: str,
    text: str,
    source_file: str,
) -> list[dict]:
    chunks = chunk_text(text=text)
    records: list[dict] = []
    for idx, chunk in enumerate(chunks):
        records.append(
            {
                "chunk_index": idx,
                "content": chunk,
                "embedding": embed_text(chunk),
                "metadata": {
                    "doc_id": document_id,
                    "group_id": group_id,
                    "source_file": source_file,
                    "section": f"chunk-{idx}",
                },
            }
        )
    return records

