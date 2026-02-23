"""SQLAlchemy ORM models."""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class Student(Base):
    """Student model with face encoding for recognition."""

    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(50), unique=True, index=True, nullable=False)  # Roll number / ID
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=True)
    course = Column(String(255), nullable=True)
    face_encoding = Column(Text, nullable=True)  # JSON list of 128 floats
    photo_path = Column(String(512), nullable=True)  # Optional path to reference photo
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    attendance_records = relationship("AttendanceRecord", back_populates="student", cascade="all, delete-orphan")


class AttendanceRecord(Base):
    """Daily attendance record per student."""

    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    marked_at = Column(DateTime, default=datetime.utcnow)
    source = Column(String(50), default="webcam")  # webcam, manual, etc.
    notes = Column(String(512), nullable=True)

    student = relationship("Student", back_populates="attendance_records")

    __table_args__ = ({"sqlite_autoincrement": True},)
