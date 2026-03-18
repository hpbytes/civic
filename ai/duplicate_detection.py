from datetime import datetime, timedelta
from typing import Optional


def normalize_text(text: str) -> str:
    text_l = (text or "").lower().strip()
    for token in [",", ".", "!", "?", "-", "_", "(", ")"]:
        text_l = text_l.replace(token, " ")
    return " ".join(text_l.split())


def jaccard_similarity(a: str, b: str) -> float:
    set_a = set(normalize_text(a).split())
    set_b = set(normalize_text(b).split())
    if not set_a and not set_b:
        return 1.0
    union = len(set_a.union(set_b))
    return len(set_a.intersection(set_b)) / union if union else 0.0


def is_duplicate(candidate_text: str, existing_text: str, same_category: bool) -> bool:
    similarity = jaccard_similarity(candidate_text, existing_text)
    threshold = 0.65 if same_category else 0.8
    return similarity >= threshold


def within_recent_window(created_at: Optional[datetime], hours: int = 72) -> bool:
    if not created_at:
        return False
    return created_at >= datetime.utcnow() - timedelta(hours=hours)
