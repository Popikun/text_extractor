import re
from typing import List, Dict, Any


EVENT_PATTERNS = {
    "INCIDENT": [
        r"\b(недоступен|недоступна|недоступно|сбой|отказ|падение|авария|инцидент|ошибка|проблема|поломка|аварийн)\b",
        r"\b(down|failed|failure|error|crash|incident)\b",
    ],
    "RECOVERY": [
        r"\b(восстановлен|восстановлена|восстановлено|устранён|устранена|исправлен|запущен|заработал)\b",
        r"\b(recovered|restored|fixed|resolved|repaired)\b",
    ],
    "UPDATE": [
        r"\b(обновлён|обновлена|обновлено|установлен|развёрнут|выпущен|релиз|патч|версия)\b",
        r"\b(updated|installed|deployed|released|patched)\b",
    ],
    "MAINTENANCE": [
        r"\b(профилактика|технические работы|обслуживание|плановые работы)\b",
        r"\b(maintenance|scheduled)\b",
    ],
}


def extract_events(text: str, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    text_lower = text.lower()
    events = []

    # 1. Определяем тип события по паттернам
    detected_types = []
    for event_type, patterns in EVENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text_lower):
                detected_types.append(event_type)
                break

    # 2. Если тип не определён — пропускаем
    if not detected_types:
        return events

    # 3. Собираем связанные сущности
    related_entities = {}
    for ent in entities:
        t = ent["type"]
        if t not in related_entities:
            related_entities[t] = []
        related_entities[t].append(ent["value"])

    # 4. Формируем события
    for event_type in detected_types:
        time_info = None
        if "TIME" in related_entities:
            time_info = related_entities["TIME"][0]
        elif "DATE" in related_entities:
            time_info = related_entities["DATE"][0]

        # Определяем основной объект (сервер/сервис)
        main_object = None
        if "SERVER" in related_entities:
            main_object = related_entities["SERVER"][0]
        elif "ORGANIZATION" in related_entities:
            main_object = related_entities["ORGANIZATION"][0]
        elif "MISC" in related_entities:
            main_object = related_entities["MISC"][0]

        confidence = 0.85 if main_object else 0.7

        event = {
            "event_type": event_type,
            "details_json": {
                "main_object": main_object,
                "time": time_info,
                "related_entities": related_entities,
                "description": _extract_sentence_with_trigger(text, event_type),
            },
            "confidence": confidence,
        }
        events.append(event)

    return events


def _extract_sentence_with_trigger(text: str, event_type: str) -> str:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    for sent in sentences:
        for pattern in EVENT_PATTERNS.get(event_type, []):
            if re.search(pattern, sent.lower()):
                return sent.strip()[:500]
    return text[:500]