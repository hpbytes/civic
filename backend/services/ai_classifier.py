from ai.complaint_classifier import classify_complaint


def process_text(text: str) -> dict:
    return classify_complaint(text)
