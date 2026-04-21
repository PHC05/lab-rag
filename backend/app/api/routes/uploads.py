from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas.document import TaskStatusResponse, UploadAcceptedResponse
from app.services.file_storage import file_extension, persist_upload
from app.services.state_store import create_document, create_task, get_task
from app.services.task_dispatcher import enqueue_ingestion

router = APIRouter(tags=["uploads"])


@router.post("/upload", response_model=UploadAcceptedResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    file: UploadFile = File(...),
    group_id: str = Form(...),
    uploader_id: str = Form("unknown"),
) -> UploadAcceptedResponse:
    settings = get_settings()
    ext = file_extension(file.filename)
    if ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported extension {ext}. Allowed: {', '.join(settings.allowed_extensions)}",
        )

    document_id = uuid4().hex
    file_path, size = await persist_upload(file, document_id=document_id)
    if size > settings.max_upload_size_mb * 1024 * 1024:
        Path(file_path).unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max is {settings.max_upload_size_mb}MB.",
        )

    task_id = uuid4().hex
    create_document(
        document_id=document_id,
        title=file.filename or f"untitled-{datetime.utcnow().isoformat()}",
        file_type=ext.lstrip("."),
        group_id=group_id,
        uploader_id=uploader_id,
        file_path=file_path,
        status="PROCESSING",
    )
    create_task(task_id=task_id, document_id=document_id, task_type="INGEST")
    enqueue_ingestion(
        task_id=task_id,
        document_id=document_id,
        group_id=group_id,
        file_path=file_path,
        task_type="INGEST",
    )
    return UploadAcceptedResponse(
        document_id=document_id,
        task_id=task_id,
        status_url=f"{settings.api_prefix}/upload/{task_id}",
    )


@router.get("/upload/{task_id}", response_model=TaskStatusResponse)
def get_upload_task_status(task_id: str) -> TaskStatusResponse:
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return TaskStatusResponse(**task)
