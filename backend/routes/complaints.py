import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile

from ai.duplicate_detection import is_duplicate, within_recent_window
from backend.database.db import get_cursor
from backend.services.ai_classifier import process_text
from backend.services.geo_cluster import detect_cluster
from backend.services.ticket_generator import generate_ticket_id
from notifications.sms_service import send_sms

router = APIRouter(tags=["complaints"])

CATEGORIES = {
    "Water Supply",
    "Roads & Potholes",
    "Electricity",
    "Sanitation",
    "Public Health",
    "Street Lights",
    "Drainage",
}

UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def rate_limiter(request: Request):
    ip = request.client.host if request.client else "unknown"
    now = datetime.utcnow().timestamp()
    state = getattr(rate_limiter, "state", {})
    history = [t for t in state.get(ip, []) if now - t < 60]
    if len(history) >= 20:
        raise HTTPException(status_code=429, detail="Too many requests. Try again in a minute.")
    history.append(now)
    state[ip] = history
    rate_limiter.state = state


def validate_phone(phone: str):
    if not re.fullmatch(r"\+?[0-9]{10,15}", phone or ""):
        raise HTTPException(status_code=400, detail="Invalid phone number")


def sanitize_text(value: str, field_name: str, max_len: int = 1000) -> str:
    value = (value or "").strip()
    if not value:
        raise HTTPException(status_code=400, detail=f"{field_name} is required")
    if len(value) > max_len:
        raise HTTPException(status_code=400, detail=f"{field_name} is too long")
    return value


def validate_category(category: str) -> str:
    if category not in CATEGORIES:
        raise HTTPException(status_code=400, detail="Invalid category")
    return category


def save_image(image: Optional[UploadFile]) -> Optional[str]:
    if not image:
        return None

    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if image.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Unsupported image type")

    data = image.file.read()
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image exceeds 5MB")

    img_kind = detect_image_kind(data)
    if img_kind not in {"jpeg", "png", "webp"}:
        raise HTTPException(status_code=400, detail="Corrupted or invalid image file")

    safe_name = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}.{img_kind}"
    output_path = UPLOAD_DIR / safe_name
    with open(output_path, "wb") as file:
        file.write(data)

    return str(output_path)


def detect_image_kind(data: bytes) -> Optional[str]:
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "webp"
    return None


def find_duplicate(description: str, category: str) -> Optional[str]:
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT ticket_id, description, category, created_at
            FROM complaints
            ORDER BY created_at DESC
            LIMIT 100
            """
        )
        recent = cursor.fetchall()

    for row in recent:
        if not within_recent_window(row.get("created_at")):
            continue
        if is_duplicate(description, row.get("description", ""), row.get("category") == category):
            return row.get("ticket_id")
    return None


def fetch_complaints_for_cluster(category: str):
    seven_days_ago = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT ticket_id, category, location, latitude, longitude
            FROM complaints
            WHERE category = %s
              AND created_at >= %s
            """,
            (category, seven_days_ago),
        )
        return cursor.fetchall()


@router.post("/complaint")
async def create_complaint(
    request: Request,
    citizen_name: str = Form(...),
    phone: str = Form(...),
    location: Optional[str] = Form(None),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    category: str = Form(...),
    description: str = Form(...),
    channel: str = Form("Urban"),
    village: Optional[str] = Form(None),
    language: str = Form("English"),
    image: Optional[UploadFile] = File(None),
    _: None = Depends(rate_limiter),
):
    validate_phone(phone)
    citizen_name = sanitize_text(citizen_name, "citizen_name", 120)
    description = sanitize_text(description, "description", 3000)
    category = validate_category(category)
    channel = channel if channel in {"Urban", "Rural"} else "Urban"

    ai_result = process_text(description)
    duplicate_of = find_duplicate(description, ai_result["category"])
    image_path = save_image(image)

    # Retry ticket generation in the rare case of collisions.
    ticket_id = generate_ticket_id()
    for _attempt in range(5):
        with get_cursor() as cursor:
            cursor.execute("SELECT 1 FROM complaints WHERE ticket_id = %s", (ticket_id,))
            if not cursor.fetchone():
                break
        ticket_id = generate_ticket_id()

    with get_cursor(commit=True) as cursor:
        cursor.execute(
            """
            INSERT INTO complaints (
                ticket_id, citizen_name, phone, location, latitude, longitude, category,
                description, status, department, urgency, channel, sentiment, summary,
                village, language, image_path, duplicate_of
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                ticket_id,
                citizen_name,
                phone,
                location,
                latitude,
                longitude,
                ai_result["category"],
                description,
                "Pending",
                ai_result["department"],
                ai_result["urgency"],
                channel,
                ai_result["sentiment"],
                ai_result["summary"],
                village,
                language,
                image_path,
                duplicate_of,
            ),
        )

        cursor.execute(
            """
            INSERT INTO complaint_history (ticket_id, status, updated_by, notes)
            VALUES (%s, %s, %s, %s)
            """,
            (ticket_id, "Pending", "system", "Complaint created"),
        )

    category_rows = fetch_complaints_for_cluster(ai_result["category"])
    cluster = detect_cluster(category_rows)
    if cluster["cluster_detected"]:
        with get_cursor(commit=True) as cursor:
            cursor.execute("UPDATE complaints SET cluster_alert = TRUE WHERE ticket_id = %s", (ticket_id,))

    sms_text = f"CivicBridge ticket {ticket_id} created. Status: Pending. ETA: {ai_result['resolution_eta']}"
    send_sms(phone, sms_text)

    return {
        "ticket_id": ticket_id,
        "category": ai_result["category"],
        "department": ai_result["department"],
        "urgency": ai_result["urgency"],
        "sentiment": ai_result["sentiment"],
        "summary": ai_result["summary"],
        "resolution_eta": ai_result["resolution_eta"],
        "duplicate_of": duplicate_of,
        "cluster_alert": cluster,
    }


@router.get("/complaint/{ticket_id}")
def get_complaint(ticket_id: str):
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM complaints WHERE ticket_id = %s", (ticket_id,))
        complaint = cursor.fetchone()

    if not complaint:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return complaint


@router.get("/complaints")
def list_complaints(status: Optional[str] = None, category: Optional[str] = None, channel: Optional[str] = None):
    clauses = []
    values = []

    if status:
        clauses.append("status = %s")
        values.append(status)
    if category:
        clauses.append("category = %s")
        values.append(category)
    if channel:
        clauses.append("channel = %s")
        values.append(channel)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    with get_cursor() as cursor:
        cursor.execute(f"SELECT * FROM complaints {where_sql} ORDER BY created_at DESC", tuple(values))
        rows = cursor.fetchall()

    return {"count": len(rows), "items": rows}


@router.put("/complaint/{ticket_id}/status")
def update_complaint_status(ticket_id: str, payload: dict):
    new_status = (payload.get("status") or "").strip()
    updated_by = (payload.get("updated_by") or "officer").strip()
    notes = (payload.get("notes") or "").strip()

    if new_status not in {"Pending", "In Progress", "Resolved"}:
        raise HTTPException(status_code=400, detail="Invalid status")

    resolved_at = datetime.utcnow() if new_status == "Resolved" else None

    with get_cursor(commit=True) as cursor:
        cursor.execute("SELECT phone FROM complaints WHERE ticket_id = %s", (ticket_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Ticket not found")

        cursor.execute(
            "UPDATE complaints SET status = %s, resolved_at = %s WHERE ticket_id = %s",
            (new_status, resolved_at, ticket_id),
        )

        cursor.execute(
            """
            INSERT INTO complaint_history (ticket_id, status, updated_by, notes)
            VALUES (%s, %s, %s, %s)
            """,
            (ticket_id, new_status, updated_by, notes or "Status updated"),
        )

    send_sms(row["phone"], f"CivicBridge ticket {ticket_id} updated to {new_status}")

    return {"ticket_id": ticket_id, "status": new_status}
