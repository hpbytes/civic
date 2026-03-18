from typing import Dict

from ivr.speech_processing import speech_to_text

LANGUAGE_MAP = {
    "1": "Tamil",
    "2": "Hindi",
    "3": "Telugu",
    "4": "English",
}


def handle_twilio_flow(payload: Dict) -> Dict:
    digits = (payload.get("Digits") or "4").strip()
    language = LANGUAGE_MAP.get(digits, "English")

    caller = payload.get("From", "Unknown")
    name = payload.get("CallerName", "Citizen")
    village = payload.get("Village", "Unknown Village")
    spoken_text = payload.get("SpeechResult")

    if not spoken_text and payload.get("RecordingUrl"):
        spoken_text = speech_to_text(payload.get("RecordingUrl"))

    follow_up_days = payload.get("DaysIssueExists", "Unknown")

    return {
        "caller": caller,
        "language": language,
        "name": name,
        "village": village,
        "description": (spoken_text or "General civic complaint").strip(),
        "days_issue_exists": follow_up_days,
    }
