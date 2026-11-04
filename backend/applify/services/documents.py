import uuid
from pathlib import Path
from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import Session

from applify.db.models import Document
from applify.services.pdf_text import extract_pdf_text

DocumentType = Literal["cv"]


class UploadError(ValueError):
    pass


def detect_kind(data: bytes) -> tuple[str, str]:
    """Return (content type, file suffix). Only PDFs are accepted."""
    if data.startswith(b"%PDF-"):
        return "application/pdf", ".pdf"
    raise UploadError("Dateityp nicht unterstützt, erlaubt: PDF")


def store_document(
    session: Session,
    data_dir: Path,
    user_id: int,
    doc_type: DocumentType,
    filename: str,
    data: bytes,
) -> Document:
    content_type, suffix = detect_kind(data)
    relative = Path(str(user_id)) / "documents" / f"{uuid.uuid4().hex}{suffix}"
    target = data_dir / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)

    text = extract_pdf_text(target)
    document = Document(
        user_id=user_id,
        type=doc_type,
        filename=Path(filename).name[:255] or f"dokument{suffix}",
        path=relative.as_posix(),
        content_type=content_type,
        size_bytes=len(data),
        extracted_text=text or None,
    )
    session.add(document)
    session.flush()
    return document


def delete_document(session: Session, data_dir: Path, document: Document) -> None:
    (data_dir / document.path).unlink(missing_ok=True)
    session.delete(document)


def delete_older_cvs(session: Session, data_dir: Path, user_id: int, keep_id: int) -> None:
    """Only the latest CV is kept: a new upload replaces the previous ones."""
    older = session.scalars(
        select(Document).where(
            Document.user_id == user_id, Document.type == "cv", Document.id != keep_id
        )
    )
    for document in older:
        delete_document(session, data_dir, document)


def cv_extraction_running(session: Session, user_id: int) -> bool:
    return (
        session.scalar(
            select(Document.id).where(
                Document.user_id == user_id,
                Document.type == "cv",
                Document.extraction_status == "running",
            )
        )
        is not None
    )


def get_document(session: Session, user_id: int, document_id: int) -> Document | None:
    return session.scalar(
        select(Document).where(Document.id == document_id, Document.user_id == user_id)
    )


def latest_extracted_cv(session: Session, user_id: int) -> Document | None:
    return session.scalar(
        select(Document)
        .where(
            Document.user_id == user_id,
            Document.type == "cv",
            Document.extraction_status == "done",
        )
        .order_by(Document.extracted_at.desc(), Document.id.desc())
        .limit(1)
    )
