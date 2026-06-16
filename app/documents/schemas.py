from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentOut(BaseModel):
    id: str
    filename: str
    file_type: str
    status: str
    error_message: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str


class StatusResponse(BaseModel):
    document_id: str
    status: str
    error_message: str | None = None


class AskRequest(BaseModel):
    question: str


class SourceOut(BaseModel):
    source_ref: str | None = None
    chunk_index: int
    score: float | None = None


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceOut]