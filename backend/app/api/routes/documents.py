from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.document import DeleteResponse, DocumentSummaryResponse, ReindexResponse
from app.services.state_store import (
    bump_document_version,
    create_task,
    delete_document_chunks,
    get_document,
    list_documents,
    mark_document_deleted,
    update_document_status,
)
from app.services.task_dispatcher import enqueue_ingestion

router = APIRouter(tags=["documents"])


@router.get("/docs", response_model=list[DocumentSummaryResponse])
def get_documents(group_id: str | None = Query(default=None)) -> list[DocumentSummaryResponse]:
    rows = list_documents(group_id=group_id)
    return [DocumentSummaryResponse(**row) for row in rows]


@router.post("/docs/{document_id}/reindex", response_model=ReindexResponse)
def reindex_document(document_id: str) -> ReindexResponse:
    doc = get_document(document_id)
    if not doc or doc["status"] == "DELETED":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    task_id = uuid4().hex
    bump_document_version(document_id)
    update_document_status(document_id, "PROCESSING", error_message=None)
    create_task(task_id=task_id, document_id=document_id, task_type="REINDEX")
    enqueue_ingestion(
        task_id=task_id,
        document_id=document_id,
        group_id=doc["group_id"],
        file_path=doc["file_path"],
        task_type="REINDEX",
    )
    return ReindexResponse(document_id=document_id, task_id=task_id)


@router.delete("/docs/{document_id}", response_model=DeleteResponse)
def delete_document(document_id: str) -> DeleteResponse:
    doc = get_document(document_id)
    if not doc or doc["status"] == "DELETED":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    delete_document_chunks(document_id)
    mark_document_deleted(document_id)
    return DeleteResponse(document_id=document_id)

