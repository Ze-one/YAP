from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..auth import require_role
from ..database import get_db
from ..models import AttendanceLog, LectureSession, TimetableSchedule, User, UserRole
from ..schemas import AttendanceOut
router = APIRouter(prefix='/api/lecturer', tags=['lecturer'])
@router.get('/sessions/{session_id}/feed', response_model=list[AttendanceOut])
async def feed(session_id:int, lecturer:User=Depends(require_role(UserRole.lecturer, UserRole.admin)), db:AsyncSession=Depends(get_db)):
    rows=(await db.execute(select(AttendanceLog,User).join(User,AttendanceLog.student_id==User.id).where(AttendanceLog.session_id==session_id).order_by(AttendanceLog.marked_at.desc()))).all()
    return [AttendanceOut(id=log.id, full_name=u.full_name, matricule=u.matricule, marked_at=log.marked_at, status=log.status.value) for log,u in rows]
@router.post('/sessions/{session_id}/extend/{minutes}')
async def extend(session_id:int, minutes:int, lecturer:User=Depends(require_role(UserRole.lecturer, UserRole.admin)), db:AsyncSession=Depends(get_db)):
    session=await db.get(LectureSession,session_id)
    if not session: raise HTTPException(404,'Session not found')
    session.attendance_closes_at += timedelta(minutes=min(max(minutes,1),30)); session.is_locked=False; await db.commit(); return {'ok':True}
@router.post('/sessions/{session_id}/lock')
async def lock(session_id:int, lecturer:User=Depends(require_role(UserRole.lecturer, UserRole.admin)), db:AsyncSession=Depends(get_db)):
    session=await db.get(LectureSession,session_id)
    if not session: raise HTTPException(404,'Session not found')
    session.is_locked=True; await db.commit(); return {'ok':True}
