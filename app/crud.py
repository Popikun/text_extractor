from sqlalchemy.orm import Session
from app import models, schemas
from typing import List, Optional


def create_document(db: Session, doc: schemas.DocumentCreate) -> models.Document:
    db_doc = models.Document(text=doc.text, source=doc.source, processed=False)
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    return db_doc


def get_document(db: Session, document_id: int) -> Optional[models.Document]:
    return db.query(models.Document).filter(models.Document.document_id == document_id).first()


def list_documents(db: Session, skip: int = 0, limit: int = 100) -> List[models.Document]:
    return db.query(models.Document).order_by(models.Document.created_at.desc()).offset(skip).limit(limit).all()


def mark_document_processed(db: Session, document_id: int) -> None:
    db.query(models.Document).filter(models.Document.document_id == document_id).update({"processed": True})
    db.commit()


def save_entities(db: Session, document_id: int, entities: List[dict]) -> List[models.Entity]:
    db_entities = []
    for e in entities:
        ent = models.Entity(
            document_id=document_id,
            type=e["type"],
            value=e["value"],
            start_offset=e["start_offset"],
            end_offset=e["end_offset"],
            confidence=e["confidence"],
        )
        db.add(ent)
        db_entities.append(ent)
    db.commit()
    for e in db_entities:
        db.refresh(e)
    return db_entities


def save_events(db: Session, document_id: int, events: List[dict]) -> List[models.Event]:
    db_events = []
    for ev in events:
        event = models.Event(
            document_id=document_id,
            event_type=ev["event_type"],
            details_json=ev.get("details_json"),
            confidence=ev.get("confidence", 0.0),
        )
        db.add(event)
        db_events.append(event)
    db.commit()
    for e in db_events:
        db.refresh(e)
    return db_events


def save_log(db: Session, document_id: int, stage: str, status: str, message: str = "") -> models.ProcessLog:
    log = models.ProcessLog(
        document_id=document_id,
        stage=stage,
        status=status,
        message=message,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log