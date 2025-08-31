
# core/pdf_extractor.py
from typing import List
import fitz  # PyMuPDF
def extract_pdf_text(file_bytes: bytes) -> str:
    text_parts: List[str] = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            blocks = page.get_text("blocks") or []
            blocks = sorted(blocks, key=lambda b: (round(b[1], 1), round(b[0], 1)))
            for b in blocks:
                t = (b[4] or "").strip()
                if t:
                    text_parts.append(t)
            text_parts.append("")
    return "\n\n".join(text_parts).strip()
