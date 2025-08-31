# core/suggest.py

import re
from typing import Dict, List

CTA_RE = re.compile(
    r"\b(buy|shop|learn more|sign up|subscribe|download|watch|read|follow|share|comment|register|join)\b",
    re.I,
)

def suggest_improvements(row: dict) -> str:
    """Simple suggestions based on metrics dict produced by analyze_post()."""
    s = []
    if row.get("chars", 0) > 280:
        s.append("Trim to ≤280 chars (make it punchier).")
    if row.get("hashtags", 0) == 0:
        s.append("Add 1–3 relevant hashtags.")
    if row.get("hashtags", 0) > 5:
        s.append("Reduce hashtag count to avoid spammy look.")
    if row.get("mentions", 0) == 0:
        s.append("Mention a relevant handle for reach (optional).")
    if row.get("emoji", 0) == 0:
        s.append("Add 1 emoji to add warmth (optional).")
    if row.get("urls", 0) > 1:
        s.append("Keep only one link; too many links hurt CTR.")
    if row.get("sentiment", 0.0) < 0.0:
        s.append("Rephrase to a more positive/curious tone.")
    post_text = row.get("post", "")
    if post_text and not CTA_RE.search(post_text):
        s.append("Add a clear CTA (e.g., “Learn more”, “Watch”).")
    return " • ".join(s) if s else "Looks good—minor tweaks only."


# ---- Pro helpers (no-ML) ------------------------------------------------------

_STOP = {
    "the","a","an","and","or","but","for","nor","on","in","at","to","from","by","with",
    "of","is","are","was","were","be","being","been","it","this","that","these","those",
    "i","you","he","she","we","they","them","our","your","their","as","if","then","so",
    "than","too","very","can","could","should","would","will","just","about","into","over",
    "also","more","most","much","many","some","any","each","few","lot","lots","via","check",
    "new","today","now"
}

def _word_tokens(txt: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9]{3,}", txt.lower())

def _recommend_hashtags(post: str, k: int = 3) -> List[str]:
    counts = {}
    for w in _word_tokens(post):
        if w in _STOP or w.isdigit():
            continue
        counts[w] = counts.get(w, 0) + 1
    cand = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    tags = [w for w, _ in cand[:max(0, k)]] if cand else []
    uniq = []
    for t in tags:
        t = t.lstrip("#")
        if t and t not in uniq:
            uniq.append(t)
    return uniq

def _infer_cta(post: str) -> str:
    p = post.lower()
    if re.search(r"\b(register|signup|sign up|join)\b", p):
        return "Sign up today →"
    if re.search(r"\b(sale|discount|offer|deal|shop)\b", p):
        return "Shop now →"
    if re.search(r"\b(video|watch|webinar|demo)\b", p):
        return "Watch now →"
    if re.search(r"\b(blog|article|guide|read more)\b", p) or "http" in p:
        return "Read more →"
    return "Learn more →"

def _first_url(post: str) -> str:
    m = re.search(r"https?://\S+", post)
    return m.group(0) if m else ""

def _trim_to_limit(txt: str, limit: int) -> str:
    if len(txt) <= limit:
        return txt
    cut = txt[:limit]
    last_dot = cut.rfind(". ")
    if last_dot > limit * 0.6:
        return cut[:last_dot+1].strip()
    last_space = cut.rfind(" ")
    return (cut[:last_space] if last_space > 0 else cut).strip() + "…"

def suggest_improvements_pro(post: str, metrics: Dict) -> Dict:
    """Rule-based, NO-ML 'pro' suggestions + rewrite + score + hashtags + CTA."""
    s: List[str] = []
    m = metrics or {}
    chars = int(m.get("chars", len(post)))
    words = int(m.get("words", len(post.split())))
    urls = int(m.get("urls", 0))
    hashtags = int(m.get("hashtags", 0))
    mentions = int(m.get("mentions", 0))
    emoji = int(m.get("emoji", 0))
    sentiment = float(m.get("sentiment", 0.0))

    # Suggestions
    if chars > 280:
        s.append("Trim to ≤280 characters (tighter hook up front).")
    if words < 8:
        s.append("Add a bit more context—one extra line for clarity.")
    if urls > 1:
        s.append("Keep only one link; multiple links dilute clicks.")
    if hashtags == 0:
        s.append("Add 1–3 relevant hashtags for discovery.")
    elif hashtags > 5:
        s.append("Reduce hashtags to 1–3 to avoid looking spammy.")
    if mentions == 0:
        s.append("Mention a relevant handle to extend reach (optional).")
    if emoji == 0:
        s.append("Add 1 tasteful emoji to add warmth (optional).")
    elif emoji > 3:
        s.append("Reduce emoji to ≤2 to keep it clean.")
    if sentiment < -0.05:
        s.append("Rephrase the negative phrasing or add upside/benefit.")
    if not CTA_RE.search(post):
        s.append('Add a clear call-to-action (e.g., "Learn more", "Watch").')

    # Score (0–100)
    score = 60
    score += 10 if chars <= 280 else -10
    score += 10 if 1 <= hashtags <= 3 else (-10 if hashtags == 0 else -5)
    score += 5 if urls <= 1 else -5
    score += 5 if mentions > 0 else 0
    score += 5 if 1 <= emoji <= 2 else (-2 if emoji == 0 else -2)
    score += 5 if sentiment >= 0.2 else (-5 if sentiment <= -0.1 else 0)
    score += 10 if CTA_RE.search(post) else -10
    score = max(0, min(100, score))

    # Recommendations
    tags = _recommend_hashtags(post, k=3)
    cta = _infer_cta(post)

    # Build rewrite
    url = _first_url(post)
    base = post
    if urls > 1 and url:
        base = re.sub(r"https?://\S+", "", post).strip() + f" {url}"
    if not CTA_RE.search(base):
        base = base.strip()
        if not base.endswith(("!", ".", "…")):
            base += "."
        base += f" {cta}"
    if tags:
        tag_str = " ".join([f"#{t}" for t in tags[:3]])
        base = base.strip() + f" {tag_str}"
    rewrite = _trim_to_limit(base.strip(), 280)

    return {
        "suggestions": s,
        "score": int(score),
        "hashtags": tags,
        "cta": cta,
        "rewrite": rewrite,
    }
