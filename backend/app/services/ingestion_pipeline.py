
import hashlib
import re
from pathlib import Path


def parse_document(file_path: str) -> str:
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext in {".md", ".txt"}:
        text = _read_text_file(path)
        if ext == ".md":
            return _parse_markdown_text(text)
        return _normalize_text(text)

    if ext == ".pdf":
        return _parse_pdf(path)

    if ext == ".docx":
        return _parse_docx(path)

    raise ValueError(f"Unsupported parser extension: {ext}")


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
    # 占位 embedding：用于先跑通流程，后续替换为真实 embedding API。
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


def _read_text_file(path: Path) -> str:
    # 中文文档常见多编码，按顺序尝试，避免直接解码失败。
    for encoding in ("utf-8", "utf-8-sig", "gb18030", "gbk"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue

    return path.read_text(encoding="utf-8", errors="ignore")


def _parse_pdf(path: Path) -> str:
    # 延迟导入依赖，避免未安装 pypdf 时影响其他文件类型解析。
    try:
        from pypdf import PdfReader
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("Missing dependency for PDF parsing: pypdf") from exc

    reader = PdfReader(str(path))
    pages: list[str] = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")

    return _normalize_text("\n".join(pages))


def _parse_docx(path: Path) -> str:
    # 提取段落与表格文本，保留 Word 文档中的主要语义内容。
    try:
        from docx import Document
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("Missing dependency for DOCX parsing: python-docx") from exc

    doc = Document(str(path))
    lines: list[str] = []

    for para in doc.paragraphs:
        lines.append(para.text or "")

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            lines.append(" | ".join(cells))

    return _normalize_text("\n".join(lines))


def _parse_markdown_text(text: str) -> str:
    # 适度清洗 Markdown 标记，让检索和切分更聚焦正文语义。
    content = re.sub(r"```[\s\S]*?```", " ", text)
    content = re.sub(r"`([^`]*)`", r"\1", content)
    content = re.sub(r"!\[[^\]]*]\([^)]+\)", " ", content)
    content = re.sub(r"\[([^\]]+)]\([^)]+\)", r"\1", content)
    content = re.sub(r"^[>#*\-+\d\.\s]+", "", content, flags=re.MULTILINE)

    return _normalize_text(content)


def _normalize_text(text: str) -> str:
    # 统一空白与换行，降低格式噪声对后续检索质量的影响。
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
