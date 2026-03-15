"""
File parser — extracts plain text from uploaded documents.
Supports .txt, .pdf, and .docx formats.
"""

import io
import logging
from fastapi import UploadFile

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".txt", ".pdf", ".docx"}
MAX_FILE_SIZE_MB = 5


async def parse_file(file: UploadFile) -> str:
    """
    Read an uploaded file and return its text content.
    Raises ValueError for unsupported formats or oversized files.
    """
    filename = file.filename or "unknown"
    ext = _get_extension(filename)

    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Accepted formats: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    contents = await file.read()

    # Size guard
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise ValueError(f"File too large ({size_mb:.1f} MB). Maximum is {MAX_FILE_SIZE_MB} MB.")

    if ext == ".txt":
        return _parse_txt(contents)
    elif ext == ".pdf":
        return _parse_pdf(contents)
    elif ext == ".docx":
        return _parse_docx(contents)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def _get_extension(filename: str) -> str:
    """Extract lowercase file extension."""
    import os
    return os.path.splitext(filename)[1].lower()


def _parse_txt(contents: bytes) -> str:
    """Decode plain text bytes."""
    try:
        return contents.decode("utf-8")
    except UnicodeDecodeError:
        return contents.decode("latin-1")


def _parse_pdf(contents: bytes) -> str:
    """Extract text from a PDF using PyPDF2."""
    from PyPDF2 import PdfReader

    reader = PdfReader(io.BytesIO(contents))
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)

    if not pages:
        raise ValueError("Could not extract any text from the PDF. It may be scanned/image-based.")

    return "\n\n".join(pages)


def _parse_docx(contents: bytes) -> str:
    """Extract text from a Word document using python-docx."""
    from docx import Document

    doc = Document(io.BytesIO(contents))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

    if not paragraphs:
        raise ValueError("The .docx file appears to be empty.")

    return "\n\n".join(paragraphs)
