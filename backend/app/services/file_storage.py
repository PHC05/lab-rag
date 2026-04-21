from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import get_settings


async def persist_upload(file: UploadFile, *, document_id: str) -> tuple[str, int]:
    settings = get_settings()
    uploads_dir = settings.data_dir / "uploads" / document_id
    uploads_dir.mkdir(parents=True, exist_ok=True)

    safe_name = file.filename or f"unknown-{uuid4().hex}.bin"
    target_path = uploads_dir / safe_name
    content = await file.read()
    target_path.write_bytes(content)
    return str(target_path), len(content)


def file_extension(filename: str | None) -> str:
    if not filename:
        return ""
    return Path(filename).suffix.lower()

