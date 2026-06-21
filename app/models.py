from sqlalchemy import Column, Integer, String, Text, Boolean, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB  # ← добавили
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Document(Base):
    __tablename__ = "documents"

    document_id = Column(Integer, primary_key=True, index=True)
    source = Column(Text, default="web")
    text = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed = Column(Boolean, default=False)

    entities = relationship("Entity", back_populates="document", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="document", cascade="all, delete-orphan")
    logs = relationship("ProcessLog", back_populates="document", cascade="all, delete-orphan")


class Entity(Base):
    __tablename__ = "entities"

    entity_id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.document_id"), nullable=False)
    type = Column(String(100), nullable=False)
    value = Column(Text, nullable=False)
    start_offset = Column(Integer, nullable=False)
    end_offset = Column(Integer, nullable=False)
    confidence = Column(Float, nullable=False)

    document = relationship("Document", back_populates="entities")


class Event(Base):
    __tablename__ = "events"
    event_id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.document_id"), nullable=False)
    event_type = Column(String(100), nullable=False)
    details_json = Column(JSONB, nullable=True)
    confidence = Column(Float, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    document = relationship("Document", back_populates="events")


class Annotation(Base):
    __tablename__ = "annotations"
    annotation_id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.document_id"), nullable=False)
    entity_correction = Column(JSONB, nullable=True)
    event_correction = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ProcessLog(Base):
    __tablename__ = "process_logs"

    log_id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.document_id"), nullable=False)
    stage = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False)
    message = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    document = relationship("Document", back_populates="logs")