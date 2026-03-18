NEGATIVE_WORDS = {
    "angry": 3,
    "frustrated": 3,
    "severe": 3,
    "emergency": 4,
    "urgent": 4,
    "critical": 4,
    "no water": 4,
    "danger": 4,
    "illness": 3,
    "flood": 4,
}

POSITIVE_WORDS = {
    "thanks": 1,
    "resolved": 2,
    "good": 1,
}


def detect_sentiment(text: str) -> str:
    text_l = (text or "").lower()
    score = 0

    for term, weight in NEGATIVE_WORDS.items():
        if term in text_l:
            score -= weight

    for term, weight in POSITIVE_WORDS.items():
        if term in text_l:
            score += weight

    if score <= -6:
        return "Highly Frustrated"
    if score <= -3:
        return "Frustrated"
    if score < 1:
        return "Neutral"
    return "Positive"


def sentiment_urgency_boost(text: str) -> int:
    text_l = (text or "").lower()
    boost = 0

    severe_terms = ["emergency", "critical", "hospital", "children", "5 days", "7 days", "10 days"]
    for term in severe_terms:
        if term in text_l:
            boost += 1

    return min(boost, 3)
