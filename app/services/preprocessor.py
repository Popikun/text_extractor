import re
from razdel import sentenize, tokenize


def preprocess_text(text: str) -> dict:
    """Нормализация, токенизация, разбивка на предложения."""
    # Нормализация: убираем лишние пробелы, спецсимволы
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = text.strip()

    # Разбивка на предложения через razdel
    sentences = [s.text for s in sentenize(text)]
    # Токены (для справки/логирования)
    tokens = [t.text for t in tokenize(text)]

    return {
        "normalized_text": text,
        "sentences": sentences,
        "tokens": tokens,
    }