from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class UploadAcceptedResponse(BaseModel):
    document_id: str
    task_id: str
    status: str = "PROCESSING"
    status_url: str


class TaskStatusResponse(BaseModel):
    task_id: str
    document_id: str | None = None
    task_type: str
    status: str
    stage: str
    progress: int = Field(ge=0, le=100)
    error_message: str | None = None
    updated_at: datetime


class DocumentSummaryResponse(BaseModel):
    id: str
    title: str
    file_type: str
    group_id: str
    uploader_id: str
    status: str
    version: int
    created_at: datetime
    updated_at: datetime
    error_message: str | None = None


class ReindexResponse(BaseModel):
    document_id: str
    task_id: str
    status: Literal["PROCESSING"] = "PROCESSING"


class DeleteResponse(BaseModel):
    document_id: str
    status: Literal["DELETED"] = "DELETED"

