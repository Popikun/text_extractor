from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import crud, schemas, models

router = APIRouter(prefix="/annotations", tags=["annotations"])


@router.post("/{document_id}")
def create_annotation(
        document_id: int,
        data: schemas.AnnotationCreate,
        db: Session = Depends(get_db)
):
    """Создание аннотации (ручная правка результатов)"""
    doc = crud.get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Документ не найден")

    annotation = models.Annotation(
        document_id=document_id,
        entity_correction=data.entity_correction,
        event_correction=data.event_correction
    )
    db.add(annotation)
    db.commit()
    db.refresh(annotation)

    crud.save_log(db, document_id, stage="annotation", status="OK",
                  message="Создана аннотация")

    return {
        "annotation_id": annotation.annotation_id,
        "status": "created"
    }


@router.get("/{document_id}")
def get_annotations(document_id: int, db: Session = Depends(get_db)):
    """Получение всех аннотаций для документа"""
    annotations = db.query(models.Annotation).filter(
        models.Annotation.document_id == document_id
    ).all()
    return annotations