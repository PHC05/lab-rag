from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Any, Iterator

from app.core.config import get_settings

_LOCK = Lock()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _db_path() -> Path:
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    return settings.sqlite_path


@contextmanager
def _get_conn() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_state_store() -> None:
    with _LOCK, _get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS documents (
              id TEXT PRIMARY KEY,
              title TEXT NOT NULL,
              file_type TEXT NOT NULL,
              group_id TEXT NOT NULL,
              uploader_id TEXT NOT NULL,
              file_path TEXT NOT NULL,
              status TEXT NOT NULL,
              version INTEGER NOT NULL DEFAULT 1,
              error_message TEXT,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
              task_id TEXT PRIMARY KEY,
              document_id TEXT,
              task_type TEXT NOT NULL,
              status TEXT NOT NULL,
              stage TEXT NOT NULL,
              progress INTEGER NOT NULL DEFAULT 0,
              error_message TEXT,
              updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chunks (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              document_id TEXT NOT NULL,
              chunk_index INTEGER NOT NULL,
              content TEXT NOT NULL,
              embedding_json TEXT NOT NULL,
              metadata_json TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            """
        )


def create_document(
    *,
    document_id: str,
    title: str,
    file_type: str,
    group_id: str,
    uploader_id: str,
    file_path: str,
    status: str = "PROCESSING",
) -> None:
    now = _utc_now_iso()
    with _LOCK, _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO documents (
              id, title, file_type, group_id, uploader_id, file_path, status,
              version, error_message, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, NULL, ?, ?)
            """,
            (document_id, title, file_type, group_id, uploader_id, file_path, status, now, now),
        )


def get_document(document_id: str) -> dict[str, Any] | None:
    with _get_conn() as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (document_id,)).fetchone()
    return dict(row) if row else None


def list_documents(group_id: str | None = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM documents WHERE status != 'DELETED'"
    params: tuple[Any, ...] = ()
    if group_id:
        query += " AND group_id = ?"
        params = (group_id,)
    query += " ORDER BY updated_at DESC"
    with _get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def update_document_status(document_id: str, status: str, error_message: str | None = None) -> None:
    now = _utc_now_iso()
    with _LOCK, _get_conn() as conn:
        conn.execute(
            """
            UPDATE documents
            SET status = ?, error_message = ?, updated_at = ?
            WHERE id = ?
            """,
            (status, error_message, now, document_id),
        )


def bump_document_version(document_id: str) -> None:
    now = _utc_now_iso()
    with _LOCK, _get_conn() as conn:
        conn.execute(
            """
            UPDATE documents
            SET version = version + 1, updated_at = ?, error_message = NULL
            WHERE id = ?
            """,
            (now, document_id),
        )


def mark_document_deleted(document_id: str) -> None:
    now = _utc_now_iso()
    with _LOCK, _get_conn() as conn:
        conn.execute(
            """
            UPDATE documents
            SET status = 'DELETED', updated_at = ?
            WHERE id = ?
            """,
            (now, document_id),
        )


def create_task(
    *,
    task_id: str,
    document_id: str,
    task_type: str,
    status: str = "QUEUED",
    stage: str = "QUEUED",
    progress: int = 0,
) -> None:
    now = _utc_now_iso()
    with _LOCK, _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO tasks (task_id, document_id, task_type, status, stage, progress, error_message, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, NULL, ?)
            """,
            (task_id, document_id, task_type, status, stage, progress, now),
        )


def update_task(
    task_id: str,
    *,
    status: str | None = None,
    stage: str | None = None,
    progress: int | None = None,
    error_message: str | None = None,
) -> None:
    updates: list[str] = ["updated_at = ?"]
    params: list[Any] = [_utc_now_iso()]
    if status is not None:
        updates.append("status = ?")
        params.append(status)
    if stage is not None:
        updates.append("stage = ?")
        params.append(stage)
    if progress is not None:
        updates.append("progress = ?")
        params.append(progress)
    if error_message is not None:
        updates.append("error_message = ?")
        params.append(error_message)
    params.append(task_id)
    with _LOCK, _get_conn() as conn:
        conn.execute(f"UPDATE tasks SET {', '.join(updates)} WHERE task_id = ?", tuple(params))


def get_task(task_id: str) -> dict[str, Any] | None:
    with _get_conn() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
    return dict(row) if row else None


def replace_document_chunks(document_id: str, chunks: list[dict[str, Any]]) -> None:
    now = _utc_now_iso()
    with _LOCK, _get_conn() as conn:
        conn.execute("DELETE FROM chunks WHERE document_id = ?", (document_id,))
        conn.executemany(
            """
            INSERT INTO chunks (document_id, chunk_index, content, embedding_json, metadata_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    document_id,
                    chunk["chunk_index"],
                    chunk["content"],
                    json.dumps(chunk["embedding"]),
                    json.dumps(chunk["metadata"], ensure_ascii=False),
                    now,
                )
                for chunk in chunks
            ],
        )


def delete_document_chunks(document_id: str) -> None:
    with _LOCK, _get_conn() as conn:
        conn.execute("DELETE FROM chunks WHERE document_id = ?", (document_id,))

