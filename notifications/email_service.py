import os


def send_email(to_email: str, subject: str, body: str) -> dict:
    provider = os.getenv("EMAIL_PROVIDER", "mock")
    # Replace with SMTP/API integration in production.
    return {
        "provider": provider,
        "to": to_email,
        "subject": subject,
        "status": "queued",
    }
