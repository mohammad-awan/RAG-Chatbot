from sqlalchemy.orm import Session

from app.documents.models import Document
from app.rag.chunker import chunk_items
from app.rag.parser import parse_file
from app.rag.vector_store import store_document_chunks


def process_document_now(
    db: Session,
    document_id: str,
) -> None:
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        return

    try:
        document.status = "processing"
        document.error_message = None
        db.commit()

        parsed_items = parse_file(
            file_path=document.file_path,
            file_type=document.file_type,
        )

        chunks = chunk_items(parsed_items)

        if not chunks:
            raise ValueError("No readable text found in the uploaded file.")

        store_document_chunks(
            document_id=document.id,
            chunks=chunks,
        )

        document.status = "ready"
        document.error_message = None
        db.commit()

    except Exception as exc:
        db.rollback()

        document = db.query(Document).filter(Document.id == document_id).first()

        if document:
            document.status = "failed"
            document.error_message = str(exc)[:1000]
            db.commit()