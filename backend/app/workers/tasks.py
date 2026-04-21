from app.core.celery_app import celery_app
from app.services.ingestion_pipeline import build_chunks_for_index, parse_document
from app.services.state_store import (
    init_state_store,
    replace_document_chunks,
    update_document_status,
    update_task,
)


@celery_app.task(name="app.workers.tasks.ingest_document_task")
def ingest_document_task(
    *,
    task_id: str,
    document_id: str,
    group_id: str,
    file_path: str,
    task_type: str,
) -> None:
    try:
        init_state_store()
        update_task(task_id, status="RUNNING", stage="PARSING", progress=10, error_message=None)
        update_document_status(document_id, "PROCESSING", error_message=None)

        text = parse_document(file_path)
        update_task(task_id, stage="CHUNKING", progress=35)

        chunks = build_chunks_for_index(
            document_id=document_id,
            group_id=group_id,
            text=text,
            source_file=file_path,
        )
        update_task(task_id, stage="INDEXING", progress=70)

        replace_document_chunks(document_id, chunks)

        update_document_status(document_id, "READY", error_message=None)
        update_task(task_id, status="SUCCEEDED", stage="COMPLETED", progress=100, error_message=None)
    except Exception as exc:  # noqa: BLE001
        update_document_status(document_id, "FAILED", error_message=str(exc))
        update_task(
            task_id,
            status="FAILED",
            stage="FAILED",
            progress=100,
            error_message=f"{task_type} failed: {exc}",
        )
