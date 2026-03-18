import os


def send_sms(phone: str, message: str) -> dict:
    provider = os.getenv("SMS_PROVIDER", "mock")
    # This mock-friendly implementation keeps local runs simple and safe.
    return {
        "provider": provider,
        "phone": phone,
        "message": message,
        "status": "queued",
    }
