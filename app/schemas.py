from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime


class EntityOut(BaseModel):
    entity_id: int
    type: str
    value: str
    start_offset: int
    end_offset: int
    confidence: float

    class Config:
        from_attributes = True


class EventOut(BaseModel):
    event_id: int
    event_type: str
    details_json: Optional[Dict[str, Any]] = None
    confidence: float
    timestamp: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentCreate(BaseModel):
    text: str
    source: str = "web"


class DocumentOut(BaseModel):
    document_id: int
    source: str
    text: str
    created_at: datetime
    processed: bool
    entities: List[EntityOut] = []
    events: List[EventOut] = []

    class Config:
        from_attributes = True


class DocumentListItem(BaseModel):
    document_id: int
    source: str
    created_at: datetime
    processed: bool
    text_preview: str

    class Config:
        from_attributes = True


class AnalysisResult(BaseModel):
    document_id: int
    entities: List[EntityOut]
    events: List[EventOut]
    status: str

class AnnotationCreate(BaseModel):
    entity_correction: Optional[List[Dict[str, Any]]] = None
    event_correction: Optional[List[Dict[str, Any]]] = None