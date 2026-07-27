import enum
from datetime import datetime, time
from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Time, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class UserRole(str, enum.Enum):
    student = 'student'
    lecturer = 'lecturer'
    admin = 'admin'

class AttendanceStatus(str, enum.Enum):
    present = 'present'
    absent = 'absent'
    excused = 'excused'

class ClassCohort(Base):
    __tablename__ = 'class_cohorts'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    students: Mapped[list['User']] = relationship(back_populates='cohort')

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(160))
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), index=True)
    matricule: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    cohort_id: Mapped[int | None] = mapped_column(ForeignKey('class_cohorts.id', ondelete='SET NULL'))
    device_fingerprint_hash: Mapped[str | None] = mapped_column(String(128))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    cohort: Mapped[ClassCohort | None] = relationship(back_populates='students')

class TimetableSchedule(Base):
    __tablename__ = 'timetable_schedules'
    id: Mapped[int] = mapped_column(primary_key=True)
    cohort_id: Mapped[int] = mapped_column(ForeignKey('class_cohorts.id', ondelete='CASCADE'), index=True)
    course_code: Mapped[str] = mapped_column(String(40), index=True)
    course_name: Mapped[str] = mapped_column(String(180))
    lecturer_email: Mapped[str] = mapped_column(String(255), index=True)
    day_of_week: Mapped[int] = mapped_column(Integer, index=True)  # Monday=0
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)
    room: Mapped[str] = mapped_column(String(80), default='TBA')
    cohort: Mapped[ClassCohort] = relationship()

class LectureSession(Base):
    __tablename__ = 'lecture_sessions'
    id: Mapped[int] = mapped_column(primary_key=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey('timetable_schedules.id', ondelete='CASCADE'), index=True)
    cohort_id: Mapped[int] = mapped_column(ForeignKey('class_cohorts.id', ondelete='CASCADE'), index=True)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    attendance_opens_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    attendance_closes_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False)
    schedule: Mapped[TimetableSchedule] = relationship()
    cohort: Mapped[ClassCohort] = relationship()
    logs: Mapped[list['AttendanceLog']] = relationship(back_populates='session')

class AttendanceLog(Base):
    __tablename__ = 'attendance_logs'
    __table_args__ = (UniqueConstraint('session_id', 'student_id', name='uq_attendance_session_student'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey('lecture_sessions.id', ondelete='CASCADE'), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    status: Mapped[AttendanceStatus] = mapped_column(Enum(AttendanceStatus), default=AttendanceStatus.present)
    marked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    ip_address: Mapped[str] = mapped_column(String(64))
    device_fingerprint_hash: Mapped[str] = mapped_column(String(128))
    overridden_by_id: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='SET NULL'))
    session: Mapped[LectureSession] = relationship(back_populates='logs')
    student: Mapped[User] = relationship(foreign_keys=[student_id])
