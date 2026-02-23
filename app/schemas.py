"""Pydantic schemas for request/response validation."""
from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


# ---------- Student ----------
class StudentBase(BaseModel):
    student_id: str = Field(..., min_length=1, max_length=50, description="Roll number / unique ID")
    name: str = Field(..., min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    course: Optional[str] = None


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    course: Optional[str] = None
    is_active: Optional[bool] = None


class StudentResponse(StudentBase):
    id: int
    is_active: bool
    created_at: datetime
    has_face_encoding: bool = False

    class Config:
        from_attributes = True


# ---------- Attendance ----------
class AttendanceMark(BaseModel):
    student_id: int  # DB id
    date: Optional[date] = None  # default today
    source: str = "webcam"
    notes: Optional[str] = None


class AttendanceRecordResponse(BaseModel):
    id: int
    student_id: int
    date: date
    marked_at: datetime
    source: str
    notes: Optional[str] = None
    student_name: Optional[str] = None
    student_roll: Optional[str] = None

    class Config:
        from_attributes = True


class AttendanceMarkResponse(BaseModel):
    success: bool
    message: str
    record: Optional[AttendanceRecordResponse] = None


# ---------- Face / Webcam ----------
class FaceRegisterResponse(BaseModel):
    success: bool
    message: str
    student: Optional[StudentResponse] = None


class FaceRecognizeResponse(BaseModel):
    success: bool
    message: str
    student: Optional[StudentResponse] = None
    attendance_marked: bool = False


# ---------- Reports ----------
class ReportRequest(BaseModel):
    start_date: date
    end_date: date
    student_ids: Optional[List[int]] = None  # None = all students


class EmailReportRequest(ReportRequest):
    to_email: EmailStr
    subject: Optional[str] = None


class ReportResponse(BaseModel):
    success: bool
    message: str
    file_path: Optional[str] = None
    download_url: Optional[str] = None
