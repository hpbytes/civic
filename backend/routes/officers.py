import hashlib
import os
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException

from backend.database.db import get_cursor
from notifications.email_service import send_email

router = APIRouter(tags=["officers"])

TOKEN_STORE = {}


def hash_password(raw: str) -> str:
    salt = os.getenv("AUTH_SALT", "civicbridge-demo-salt")
    return hashlib.sha256(f"{raw}{salt}".encode("utf-8")).hexdigest()


def issue_token(email: str) -> str:
    token = hashlib.sha256(f"{email}-{datetime.utcnow().isoformat()}".encode("utf-8")).hexdigest()
    TOKEN_STORE[token] = {"email": email, "expires": datetime.utcnow() + timedelta(hours=8)}
    return token


def assert_token(token: str):
    row = TOKEN_STORE.get(token)
    if not row or row["expires"] < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Invalid or expired token")


@router.post("/officers/register")
def register_officer(payload: dict):
    name = (payload.get("name") or "").strip()
    department = (payload.get("department") or "").strip()
    zone = (payload.get("zone") or "").strip()
    email = (payload.get("email") or "").strip().lower()
    password = (payload.get("password") or "").strip()

    if not all([name, department, zone, email, password]):
        raise HTTPException(status_code=400, detail="Missing required fields")

    with get_cursor(commit=True) as cursor:
        cursor.execute("SELECT 1 FROM officers WHERE email = %s", (email,))
        if cursor.fetchone():
            raise HTTPException(status_code=409, detail="Officer already exists")

        cursor.execute(
            """
            INSERT INTO officers (name, department, zone, email, password_hash, role)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING officer_id
            """,
            (name, department, zone, email, hash_password(password), "officer"),
        )
        officer_id = cursor.fetchone()["officer_id"]

    send_email(email, "Welcome to CivicBridge", "Your officer account has been created.")

    return {"officer_id": officer_id, "email": email}


@router.post("/officers/login")
def officer_login(payload: dict):
    email = (payload.get("email") or "").strip().lower()
    password = (payload.get("password") or "").strip()

    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM officers WHERE email = %s", (email,))
        row = cursor.fetchone()

    if not row or row["password_hash"] != hash_password(password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = issue_token(email)
    return {"token": token, "officer": {"name": row["name"], "department": row["department"], "zone": row["zone"]}}


@router.get("/officers/complaints")
def officer_complaints(token: str, status: str = None):
    assert_token(token)

    with get_cursor() as cursor:
        cursor.execute("SELECT department FROM officers WHERE email = %s", (TOKEN_STORE[token]["email"],))
        officer = cursor.fetchone()
        if not officer:
            raise HTTPException(status_code=404, detail="Officer not found")

        if status:
            cursor.execute(
                "SELECT * FROM complaints WHERE department = %s AND status = %s ORDER BY urgency DESC, created_at DESC",
                (officer["department"], status),
            )
        else:
            cursor.execute(
                "SELECT * FROM complaints WHERE department = %s ORDER BY urgency DESC, created_at DESC",
                (officer["department"],),
            )
        complaints = cursor.fetchall()

    return {"count": len(complaints), "items": complaints}


@router.put("/officers/complaints/{ticket_id}/escalate")
def escalate_issue(ticket_id: str, payload: dict):
    token = (payload.get("token") or "").strip()
    notes = (payload.get("notes") or "Escalated to senior engineer").strip()
    assert_token(token)

    actor = TOKEN_STORE[token]["email"]
    with get_cursor(commit=True) as cursor:
        cursor.execute("SELECT 1 FROM complaints WHERE ticket_id = %s", (ticket_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Ticket not found")

        cursor.execute(
            """
            INSERT INTO complaint_history (ticket_id, status, updated_by, notes)
            VALUES (%s, %s, %s, %s)
            """,
            (ticket_id, "In Progress", actor, f"ESCALATION: {notes}"),
        )

    return {"ticket_id": ticket_id, "message": "Escalation logged"}
