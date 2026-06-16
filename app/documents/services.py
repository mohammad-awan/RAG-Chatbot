import os
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.documents.models import Document


ALLOWED_EXTENSIONS = {".pdf", ".csv"}


def get_file_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


def validate_upload_file(file: UploadFile) -> str:
    ext = get_file_extension(file.filename or "")

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and CSV files are allowed.",
        )

    return ext.replace(".", "")


async def save_upload_file(file: UploadFile) -> tuple[str, str]:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    ext = get_file_extension(file.filename or "")
    safe_filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)

    with open(file_path, "wb") as buffer:
        while True:
            chunk = await file.read(1024 * 1024)

            if not chunk:
                break

            buffer.write(chunk)

    return file.filename or safe_filename, file_path


def create_document_record(
    db: Session,
    filename: str,
    file_type: str,
    file_path: str,
) -> Document:
    document = Document(
        filename=filename,
        file_type=file_type,
        file_path=file_path,
        status="queued",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_document_or_404(db: Session, document_id: str) -> Document:
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    return document