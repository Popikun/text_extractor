from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import crud, schemas
from app.services import preprocessor, ner_service, event_extractor

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/{document_id}", response_model=schemas.AnalysisResult)
def analyze_document(document_id: int, db: Session = Depends(get_db)):
    doc = crud.get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Документ не найден")
    if doc.processed:
        raise HTTPException(status_code=400, detail="Документ уже обработан")

    try:
        # 1. Предобработка
        crud.save_log(db, document_id, stage="preprocess", status="OK")
        prep = preprocessor.preprocess_text(doc.text)

        # 2. NER
        crud.save_log(db, document_id, stage="ner", status="START")
        entities = ner_service.extract_entities(prep["normalized_text"])
        crud.save_entities(db, document_id, entities)
        crud.save_log(db, document_id, stage="ner", status="OK",
                      message=f"Извлечено сущностей: {len(entities)}")

        # 3. Извлечение событий
        crud.save_log(db, document_id, stage="event_extraction", status="START")
        events = event_extractor.extract_events(prep["normalized_text"], entities)
        crud.save_events(db, document_id, events)
        crud.save_log(db, document_id, stage="event_extraction", status="OK",
                      message=f"Сформировано событий: {len(events)}")

        # 4. Помечаем документ как обработанный
        crud.mark_document_processed(db, document_id)
        crud.save_log(db, document_id, stage="complete", status="OK")

        # Возвращаем свежий документ
        doc = crud.get_document(db, document_id)
        return schemas.AnalysisResult(
            document_id=doc.document_id,
            entities=[schemas.EntityOut.model_validate(e) for e in doc.entities],
            events=[schemas.EventOut.model_validate(e) for e in doc.events],
            status="success",
        )

    except Exception as e:
        crud.save_log(db, document_id, stage="error", status="ERROR", message=str(e))
        raise HTTPException(status_code=500, detail=f"Ошибка обработки: {str(e)}")