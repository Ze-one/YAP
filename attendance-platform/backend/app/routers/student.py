from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from ..auth import require_role
from ..config import get_settings
from ..database import get_db
from ..models import AttendanceLog, LectureSession, TimetableSchedule, User, UserRole
from ..schemas import CurrentCard, MarkAttendanceRequest
from ..utils.network import get_client_ip, ip_allowed
router = APIRouter(prefix='/api/student', tags=['student'])

@router.get('/current-card', response_model=CurrentCard)
async def current_card(user: User = Depends(require_role(UserRole.student)), db: AsyncSession = Depends(get_db)):
    if not user.cohort_id: raise HTTPException(400, 'Student has no cohort')
    now = datetime.now(timezone.utc)
    stmt = select(LectureSession, TimetableSchedule).join(TimetableSchedule).where(LectureSession.cohort_id==user.cohort_id, LectureSession.ends_at >= now).order_by(LectureSession.starts_at).limit(1)
    row = (await db.execute(stmt)).first()
    if not row: return CurrentCard(session_id=None, state='closed')
    session, sched = row
    marked = (await db.execute(select(AttendanceLog.id).where(AttendanceLog.session_id==session.id, AttendanceLog.student_id==user.id))).first() is not None
    state = 'active' if session.starts_at <= now <= session.ends_at else 'upcoming'
    return CurrentCard(session_id=session.id, state=state, course_code=sched.course_code, course_name=sched.course_name, lecturer_email=sched.lecturer_email, room=sched.room, starts_at=session.starts_at, ends_at=session.ends_at, attendance_closes_at=session.attendance_closes_at, already_marked=marked)

@router.post('/mark-attendance')
async def mark_attendance(payload: MarkAttendanceRequest, request: Request, user: User = Depends(require_role(UserRole.student)), db: AsyncSession = Depends(get_db)):
    if payload.matricule.strip().lower() != (user.matricule or '').lower(): raise HTTPException(403, 'Matricule does not match account')
    if payload.device_fingerprint_hash != user.device_fingerprint_hash: raise HTTPException(403, 'Device fingerprint mismatch')
    ip = get_client_ip(request)
    if not ip_allowed(ip, get_settings().allowed_cidrs): raise HTTPException(403, 'Campus network required')
    now = datetime.now(timezone.utc)
    session = await db.get(LectureSession, payload.session_id)
    if not session or session.cohort_id != user.cohort_id: raise HTTPException(404, 'Session not found')
    if session.is_locked or not (session.attendance_opens_at <= now <= session.attendance_closes_at): raise HTTPException(409, 'Attendance window is closed')
    db.add(AttendanceLog(session_id=session.id, student_id=user.id, ip_address=ip, device_fingerprint_hash=payload.device_fingerprint_hash))
    try: await db.commit()
    except IntegrityError as exc:
        await db.rollback(); raise HTTPException(409, 'Attendance already recorded') from exc
    return {'ok': True}
