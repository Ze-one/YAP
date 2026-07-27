from datetime import datetime
from pydantic import BaseModel, EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    role: str
    device_fingerprint_hash: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    device_fingerprint: str

class CurrentCard(BaseModel):
    session_id: int | None
    state: str
    course_code: str | None = None
    course_name: str | None = None
    lecturer_email: str | None = None
    room: str | None = None
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    attendance_closes_at: datetime | None = None
    already_marked: bool = False

class MarkAttendanceRequest(BaseModel):
    session_id: int
    matricule: str
    device_fingerprint_hash: str

class AttendanceOut(BaseModel):
    id: int
    full_name: str
    matricule: str | None
    marked_at: datetime
    status: str
