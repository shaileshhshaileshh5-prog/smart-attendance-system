"""Database CRUD operations."""
from datetime import date, datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models import Student, AttendanceRecord
from app.schemas import StudentCreate, StudentUpdate, AttendanceMark
from app.face_recognition.encoder import encoding_to_json


# ---------- Students ----------
def get_student(db: Session, student_id: int) -> Optional[Student]:
    return db.query(Student).filter(Student.id == student_id).first()


def get_student_by_roll(db: Session, roll: str) -> Optional[Student]:
    return db.query(Student).filter(Student.student_id == roll).first()


def get_students(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
) -> List[Student]:
    q = db.query(Student)
    if active_only:
        q = q.filter(Student.is_active == True)
    return q.offset(skip).limit(limit).all()


def get_students_with_encodings(db: Session) -> List[tuple[int, str]]:
    """Return list of (student.id, face_encoding_json) for students that have encoding."""
    rows = (
        db.query(Student.id, Student.face_encoding)
        .filter(Student.is_active == True, Student.face_encoding.isnot(None))
        .all()
    )
    return [(r.id, r.face_encoding) for r in rows if r.face_encoding]


def create_student(db: Session, data: StudentCreate) -> Student:
    student = Student(
        student_id=data.student_id,
        name=data.name,
        email=data.email,
        course=data.course,
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


def update_student(db: Session, student: Student, data: StudentUpdate) -> Student:
    update_data = data.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(student, k, v)
    db.commit()
    db.refresh(student)
    return student


def set_student_face_encoding(db: Session, student_id: int, encoding: list) -> Optional[Student]:
    student = get_student(db, student_id)
    if not student:
        return None
    student.face_encoding = encoding_to_json(encoding)
    db.commit()
    db.refresh(student)
    return student


def delete_student(db: Session, student_id: int) -> bool:
    student = get_student(db, student_id)
    if not student:
        return False
    db.delete(student)
    db.commit()
    return True


# ---------- Attendance ----------
def get_attendance_record(
    db: Session,
    student_id: int,
    att_date: date,
) -> Optional[AttendanceRecord]:
    return (
        db.query(AttendanceRecord)
        .filter(
            AttendanceRecord.student_id == student_id,
            AttendanceRecord.date == att_date,
        )
        .first()
    )


def mark_attendance(
    db: Session,
    student_id: int,
    att_date: date,
    source: str = "webcam",
    notes: Optional[str] = None,
) -> Optional[AttendanceRecord]:
    existing = get_attendance_record(db, student_id, att_date)
    if existing:
        return existing
    record = AttendanceRecord(
        student_id=student_id,
        date=att_date,
        source=source,
        notes=notes,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_attendance_records(
    db: Session,
    start_date: date,
    end_date: date,
    student_ids: Optional[List[int]] = None,
) -> List[AttendanceRecord]:
    q = (
        db.query(AttendanceRecord)
        .join(Student)
        .filter(
            AttendanceRecord.date >= start_date,
            AttendanceRecord.date <= end_date,
        )
    )
    if student_ids is not None:
        q = q.filter(AttendanceRecord.student_id.in_(student_ids))
    return q.order_by(AttendanceRecord.date.desc(), AttendanceRecord.marked_at.desc()).all()
