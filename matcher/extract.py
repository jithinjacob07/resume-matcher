"""Turn uploaded files into plain text."""

import io

from docx import Document
from pypdf import PdfReader

MAX_BYTES = 5 * 1024 * 1024


class ExtractionError(ValueError):
    pass


def extract_text(filename: str, data: bytes) -> str:
    if len(data) > MAX_BYTES:
        raise ExtractionError("file is larger than 5 MB")
    name = filename.lower()
    try:
        if name.endswith(".pdf"):
            reader = PdfReader(io.BytesIO(data))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        elif name.endswith(".docx"):
            doc = Document(io.BytesIO(data))
            text = "\n".join(p.text for p in doc.paragraphs)
        elif name.endswith(".txt"):
            text = data.decode("utf-8", errors="ignore")
        else:
            raise ExtractionError("upload a PDF, DOCX or TXT file")
    except ExtractionError:
        raise
    except Exception as err:
        raise ExtractionError("could not read that file") from err
    if not text.strip():
        raise ExtractionError("no text found (is it a scanned image?)")
    return text
