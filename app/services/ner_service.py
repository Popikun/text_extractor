from transformers import pipeline
from functools import lru_cache
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


@lru_cache(maxsize=1)
def get_ner_pipeline():
    """Загружаем NER-модель один раз."""
    logger.info(f"Loading NER model...")
    try:
        pipe = pipeline(
            "ner",
            model="0x7o/rubert-base-massive-ner",
            aggregation_strategy="simple",
            device=-1,  # CPU
        )
        return pipe
    except Exception as e:
        logger.warning(f"Failed to load primary model: {e}. Trying fallback...")
        try:
            pipe = pipeline(
                "ner",
                model="Gherman/bert-base-NER-Russian",
                aggregation_strategy="simple",
                device=-1,
            )
            return pipe
        except Exception as e2:
            logger.error(f"Failed to load fallback model: {e2}")
            raise RuntimeError("Не удалось загрузить NER-модель")


# Маппинг BIO-тегов в типы сущностей
ENTITY_TYPE_MAP = {
    "PER": "PERSON",
    "LOC": "LOCATION",
    "ORG": "ORGANIZATION",
    "MISC": "MISC",
    "PERSON": "PERSON",
    "LOCATION": "LOCATION",
    "ORGANIZATION": "ORGANIZATION",
    "B-PER": "PERSON",
    "I-PER": "PERSON",
    "B-LOC": "LOCATION",
    "I-LOC": "LOCATION",
    "B-ORG": "ORGANIZATION",
    "I-ORG": "ORGANIZATION",
}


def extract_entities(text: str, threshold: float = None) -> list:
    """Извлечение именованных сущностей из текста."""
    if threshold is None:
        threshold = settings.NER_CONFIDENCE_THRESHOLD

    pipe = get_ner_pipeline()

    # Обрезаем текст до разумного лимита (чтобы не было переполнения модели)
    text_to_process = text[:settings.MAX_DOC_LENGTH]

    raw_entities = pipe(text_to_process)

    entities = []
    for ent in raw_entities:
        if ent["score"] < threshold:
            continue

        # Маппим тип сущности
        ent_type = ENTITY_TYPE_MAP.get(ent["entity_group"], ent["entity_group"])

        entities.append({
            "type": ent_type,
            "value": ent["word"].strip(),
            "start_offset": int(ent["start"]),
            "end_offset": int(ent["end"]),
            "confidence": float(ent["score"]),
        })

    # Дополнительно: регулярками ловим корпоративные сущности
    entities.extend(_extract_regex_entities(text))
    return entities


def _extract_regex_entities(text: str) -> list:
    """Дополнительное извлечение сущностей по регуляркам (корпоративная специфика)."""
    import re
    extra = []

    # Временные метки (HH:MM, даты)
    time_pattern = re.compile(r"\b(\d{1,2}:\d{2}(?::\d{2})?)\b")
    for m in time_pattern.finditer(text):
        extra.append({
            "type": "TIME",
            "value": m.group(1),
            "start_offset": m.start(),
            "end_offset": m.end(),
            "confidence": 0.95,
        })

    date_pattern = re.compile(r"\b(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})\b")
    for m in date_pattern.finditer(text):
        extra.append({
            "type": "DATE",
            "value": m.group(1),
            "start_offset": m.start(),
            "end_offset": m.end(),
            "confidence": 0.95,
        })

    # Серверы (srv-*, server-*)
    server_pattern = re.compile(r"\b(srv-[a-zA-Z0-9\-]+|server-[a-zA-Z0-9\-]+)\b")
    for m in server_pattern.finditer(text):
        extra.append({
            "type": "SERVER",
            "value": m.group(1),
            "start_offset": m.start(),
            "end_offset": m.end(),
            "confidence": 0.98,
        })

    # Коды ошибок (ERR-*, E\d+)
    error_pattern = re.compile(r"\b(ERR-[A-Z0-9\-]+|E\d{3,5}|error\s*code\s*\d+)\b", re.IGNORECASE)
    for m in error_pattern.finditer(text):
        extra.append({
            "type": "ERROR_CODE",
            "value": m.group(1),
            "start_offset": m.start(),
            "end_offset": m.end(),
            "confidence": 0.9,
        })

    return extra