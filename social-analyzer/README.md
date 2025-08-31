
# Social Media Content Analyzer

A Streamlit app that extracts text from PDFs or images and suggests engagement improvements
using pure heuristics.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
- Streamlit Cloud or Hugging Face Spaces.
- Include `packages.txt` so Tesseract is provisioned on the host.

## What this does (no ML)
- PDF parsing with PyMuPDF; OCR with Tesseract if you upload images.
- Metrics: length, links, hashtags, mentions, emoji, sentiment (VADER lexicon).
- Heuristics: Flesch Reading Ease, keyword extraction (frequency-based), duplicate link/hashtag cleanup,
  CTA detection, smart 280-char rewrite, hashtags suggestion (up to 3).

## Notes
- Everything runs locally—no model downloads, no API keys.
- The rewrite keeps your first URL and trims or appends CTA/hashtags as needed.
