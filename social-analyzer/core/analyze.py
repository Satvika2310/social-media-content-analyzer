
# core/analyze.py
import re
from typing import Dict
try:
    import emoji as _emoji
    _EMOJI_SET = set(_emoji.EMOJI_DATA.keys()) if hasattr(_emoji, 'EMOJI_DATA') else set()
except Exception:
    _EMOJI_SET = set()

URL_RE = re.compile(r'https?://\S+')
HASHTAG_RE = re.compile(r'(?<!\w)#\w+')
MENTION_RE = re.compile(r'(?<!\w)@\w+')

def _count_emoji(text: str) -> int:
    if _EMOJI_SET:
        return sum(1 for ch in text if ch in _EMOJI_SET)
    return sum(1 for ch in text if 0x1F300 <= ord(ch) <= 0x1FAFF)

def analyze_post(post: str, sid) -> Dict:
    words = len(post.split())
    chars = len(post)
    urls = len(URL_RE.findall(post))
    hashtags = len(HASHTAG_RE.findall(post))
    mentions = len(MENTION_RE.findall(post))
    emoji_count = _count_emoji(post)
    sentiment = float(sid.polarity_scores(post).get("compound", 0.0))
    return dict(
        post=post, words=words, chars=chars, urls=urls,
        hashtags=hashtags, mentions=mentions,
        emoji=emoji_count, sentiment=sentiment
    )
