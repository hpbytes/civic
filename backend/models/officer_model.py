from dataclasses import dataclass


@dataclass
class Officer:
    officer_id: int
    name: str
    department: str
    zone: str
    email: str
    password_hash: str
    role: str = "officer"
