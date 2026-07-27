from datetime import date, datetime, timedelta
import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..config import get_settings
from ..models import ClassCohort, TimetableSchedule, LectureSession

DAY_MAP = {'monday':0,'tuesday':1,'wednesday':2,'thursday':3,'friday':4,'saturday':5,'sunday':6}
REQUIRED = {'class_cohort','course_code','course_name','lecturer_email','day_of_week','start_time','end_time'}

def _day(v): return DAY_MAP[str(v).strip().lower()] if not str(v).isdigit() else int(v)
def _time(v): return pd.to_datetime(str(v)).time()

async def import_timetable(db: AsyncSession, file_path: str) -> int:
    df = pd.read_excel(file_path) if file_path.lower().endswith(('.xlsx','.xls')) else pd.read_csv(file_path)
    missing = REQUIRED - set(df.columns)
    if missing: raise ValueError(f'Missing columns: {", ".join(sorted(missing))}')
    count = 0; today = date.today(); settings = get_settings()
    for row in df.to_dict('records'):
        cohort_name = str(row['class_cohort']).strip()
        cohort = (await db.execute(select(ClassCohort).where(ClassCohort.name == cohort_name))).scalar_one_or_none()
        if not cohort:
            cohort = ClassCohort(name=cohort_name); db.add(cohort); await db.flush()
        schedule = TimetableSchedule(cohort_id=cohort.id, course_code=str(row['course_code']).strip(), course_name=str(row['course_name']).strip(), lecturer_email=str(row['lecturer_email']).strip().lower(), day_of_week=_day(row['day_of_week']), start_time=_time(row['start_time']), end_time=_time(row['end_time']), room=str(row.get('room','TBA')).strip() or 'TBA')
        db.add(schedule); await db.flush()
        for weeks in range(0, 16):
            d = today + timedelta(days=((schedule.day_of_week - today.weekday()) % 7) + 7 * weeks)
            starts = datetime.combine(d, schedule.start_time).astimezone(); ends = datetime.combine(d, schedule.end_time).astimezone()
            db.add(LectureSession(schedule_id=schedule.id, cohort_id=cohort.id, starts_at=starts, ends_at=ends, attendance_opens_at=starts, attendance_closes_at=starts + timedelta(minutes=settings.attendance_open_minutes)))
        count += 1
    await db.commit(); return count
