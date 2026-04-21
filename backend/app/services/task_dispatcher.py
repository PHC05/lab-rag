from app.core.config import get_settings
from app.workers.tasks import ingest_document_task


def enqueue_ingestion(
    *,
    task_id: str,
    document_id: str,
    group_id: str,
    file_path: str,
    task_type: str,
) -> None:
    settings = get_settings()
    kwargs = {
        "task_id": task_id,
        "document_id": document_id,
        "group_id": group_id,
        "file_path": file_path,
        "task_type": task_type,
    }
    if settings.task_mode == "eager":
        ingest_document_task.apply(kwargs=kwargs, throw=False)
        return
    ingest_document_task.delay(**kwargs)

