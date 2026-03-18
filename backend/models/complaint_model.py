from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Complaint:
    ticket_id: str
    citizen_name: str
    phone: str
    category: str
    description: str
    department: str
    channel: str
    status: str = "Pending"
    urgency: int = 5
    sentiment: str = "Neutral"
    summary: str = ""
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    village: Optional[str] = None
    language: str = "English"
    image_path: Optional[str] = None
    duplicate_of: Optional[str] = None
    cluster_alert: bool = False
    created_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
