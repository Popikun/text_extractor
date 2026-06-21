from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from fastapi import UploadFile, File
from app.database import get_db
from app import crud, schemas

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/", response_model=schemas.DocumentOut)
def create_document(doc: schemas.DocumentCreate, db: Session = Depends(get_db)):
    """UC-1: Загрузка документа"""
    if not doc.text.strip():
        raise HTTPException(status_code=400, detail="Текст документа не может быть пустым")
    db_doc = crud.create_document(db, doc)
    crud.save_log(db, db_doc.document_id, stage="upload", status="OK", message="Документ загружен")
    return db_doc

"""UC-2: Создание списка"""
@router.get("/", response_model=List[schemas.DocumentListItem])
def list_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    docs = crud.list_documents(db, skip=skip, limit=limit)
    result = []
    for d in docs:
        result.append(schemas.DocumentListItem(
            document_id=d.document_id,
            source=d.source,
            created_at=d.created_at,
            processed=d.processed,
            text_preview=d.text[:100] + ("..." if len(d.text) > 100 else ""),
        ))
    return result


@router.get("/{document_id}", response_model=schemas.DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """UC-3: Получение результатов"""
    doc = crud.get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Документ не найден")
    return doc

@router.post("/upload-file")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Загрузка документа из файла (DOCX/PDF)"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Файл не выбран")

    # Проверяем расширение
    if not file.filename.lower().endswith((".docx", ".pdf")):
        raise HTTPException(status_code=400, detail="Поддерживаются только DOCX и PDF файлы")

    # Читаем содержимое файла
    content = await file.read()

    # Извлекаем текст
    try:
        from app.services import file_parser
        text = file_parser.extract_text_from_file(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка извлечения текста: {str(e)}")

    if not text.strip():
        raise HTTPException(status_code=400, detail="Файл не содержит текста")

    # Создаём документ
    doc_data = schemas.DocumentCreate(text=text, source=f"file:{file.filename}")
    db_doc = crud.create_document(db, doc_data)
    crud.save_log(db, db_doc.document_id, stage="upload", status="OK",
                  message=f"Загружен файл: {file.filename}")

    return {"document_id": db_doc.document_id, "filename": file.filename}