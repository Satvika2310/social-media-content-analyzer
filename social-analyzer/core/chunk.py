
# core/chunk.py
import re
from typing import List
_SPLIT_RE = re.compile(r"\n{2,}|\r{2,}|\n\s*•\s*|\n\s*-\s+|^•\s+|^-\s+", re.MULTILINE)
def split_posts(text: str) -> List[str]:
    if not text:
        return []
    parts = [p.strip() for p in _SPLIT_RE.split(text) if p and p.strip()]
    return parts if parts else ([text.strip()] if text.strip() else [])
