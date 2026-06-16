from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db
from app.documents.models import Document
from app.documents.schemas import (
    AskRequest,
    AskResponse,
    DocumentOut,
    StatusResponse,
    UploadResponse,
)
from app.documents.services import (
    create_document_record,
    get_document_or_404,
    save_upload_file,
    validate_upload_file,
)
from app.rag.qa import answer_question
from app.worker.tasks import process_document_now


router = APIRouter(prefix="/documents", tags=["documents"])


def run_processing_in_background(document_id: str):
    db = SessionLocal()

    try:
        process_document_now(db=db, document_id=document_id)
    finally:
        db.close()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    file_type = validate_upload_file(file)
    original_filename, file_path = await save_upload_file(file)

    document = create_document_record(
        db=db,
        filename=original_filename,
        file_type=file_type,
        file_path=file_path,
    )

    background_tasks.add_task(run_processing_in_background, document.id)

    return UploadResponse(
        document_id=document.id,
        filename=document.filename,
        status=document.status,
    )


@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.query(Document).order_by(Document.created_at.desc()).all()


@router.get("/{document_id}/status", response_model=StatusResponse)
def get_document_status(
    document_id: str,
    db: Session = Depends(get_db),
):
    document = get_document_or_404(db=db, document_id=document_id)

    return StatusResponse(
        document_id=document.id,
        status=document.status,
        error_message=document.error_message,
    )


@router.post("/{document_id}/ask", response_model=AskResponse)
def ask_document(
    document_id: str,
    payload: AskRequest,
    db: Session = Depends(get_db),
):
    document = get_document_or_404(db=db, document_id=document_id)

    if document.status != "ready":
        raise HTTPException(
            status_code=400,
            detail=f"Document is not ready yet. Current status: {document.status}",
        )

    return answer_question(
        document_id=document.id,
        question=payload.question,
    )
