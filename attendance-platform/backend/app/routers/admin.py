import os, tempfile
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from ..auth import require_role
from ..database import get_db
from ..models import User, UserRole
from ..utils.timetable_parser import import_timetable
router = APIRouter(prefix='/api/admin', tags=['admin'])
SYSTEM_ENABLED = True
@router.post('/upload-timetable')
async def upload_timetable(file: UploadFile = File(...), admin: User = Depends(require_role(UserRole.admin)), db: AsyncSession = Depends(get_db)):
    suffix = os.path.splitext(file.filename or '')[1].lower()
    if suffix not in {'.csv','.xlsx','.xls'}: raise HTTPException(400, 'Upload CSV or Excel timetable files only')
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read()); path = tmp.name
    try: imported = await import_timetable(db, path)
    except Exception as exc: raise HTTPException(400, str(exc)) from exc
    finally: os.unlink(path)
    return {'imported_schedules': imported}
@router.post('/system-switch/{enabled}')
async def system_switch(enabled: bool, admin: User = Depends(require_role(UserRole.admin))):
    global SYSTEM_ENABLED; SYSTEM_ENABLED = enabled; return {'enabled': SYSTEM_ENABLED}
@router.get('/reports.csv')
async def reports(admin: User = Depends(require_role(UserRole.admin))):
    return StreamingResponse(iter(['student,session,status,marked_at\n']), media_type='text/csv', headers={'Content-Disposition':'attachment; filename=attendance-report.csv'})
