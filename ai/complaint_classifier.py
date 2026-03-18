from ai.sentiment_analysis import detect_sentiment, sentiment_urgency_boost

CATEGORY_RULES = {
    "Water Supply": ["water", "drinking", "tap", "pipe", "no water", "sewage mixing"],
    "Roads & Potholes": ["pothole", "road", "street damage", "broken road", "tar"],
    "Electricity": ["power", "electricity", "transformer", "voltage", "outage"],
    "Sanitation": ["garbage", "waste", "toilet", "cleaning", "sanitation"],
    "Public Health": ["mosquito", "fever", "clinic", "health", "dengue"],
    "Street Lights": ["street light", "dark", "lamp", "no light"],
    "Drainage": ["drainage", "drain", "flood", "stagnant water", "sewer"],
}

DEPARTMENT_MAP = {
    "Water Supply": "Chennai Water Board",
    "Roads & Potholes": "Highways and Roads Department",
    "Electricity": "Tamil Nadu Electricity Board",
    "Sanitation": "City Sanitation Department",
    "Public Health": "Public Health Department",
    "Street Lights": "Municipal Electrical Wing",
    "Drainage": "Storm Water Drain Department",
}


def classify_complaint(text: str) -> dict:
    text_l = (text or "").lower()
    best_category = "Sanitation"
    best_hits = 0

    for category, keywords in CATEGORY_RULES.items():
        hits = sum(1 for keyword in keywords if keyword in text_l)
        if hits > best_hits:
            best_hits = hits
            best_category = category

    base_urgency = min(10, 4 + best_hits * 2)
    urgency = min(10, base_urgency + sentiment_urgency_boost(text_l))
    sentiment = detect_sentiment(text_l)
    department = DEPARTMENT_MAP[best_category]
    summary = summarize_text(text)

    resolution_eta = "24 hours" if urgency >= 8 else "48 hours" if urgency >= 6 else "72 hours"

    return {
        "category": best_category,
        "department": department,
        "urgency": urgency,
        "sentiment": sentiment,
        "summary": summary,
        "resolution_eta": resolution_eta,
    }


def summarize_text(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return "No summary available"

    words = text.split()
    if len(words) <= 20:
        return text

    return " ".join(words[:20]) + "..."
