from docx import Document as DocxDocument
from PyPDF2 import PdfReader
import io


def extract_text_from_file(file_content: bytes, filename: str) -> str:
    """Извлекает текст из DOCX или PDF файла."""
    filename_lower = filename.lower()

    if filename_lower.endswith(".docx"):
        return _extract_from_docx(file_content)
    elif filename_lower.endswith(".pdf"):
        return _extract_from_pdf(file_content)
    else:
        raise ValueError(f"Неподдерживаемый формат файла: {filename}")


def _extract_from_docx(file_content: bytes) -> str:
    """Извлечение текста из DOCX."""
    doc = DocxDocument(io.BytesIO(file_content))
    paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
    return "\n".join(paragraphs)


def _extract_from_pdf(file_content: bytes) -> str:
    """Извлечение текста из PDF."""
    reader = PdfReader(io.BytesIO(file_content))
    text_parts = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            text_parts.append(text)
    return "\n".join(text_parts)