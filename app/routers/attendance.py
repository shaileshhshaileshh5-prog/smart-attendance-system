"""Attendance marking and listing API."""
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AttendanceMark, AttendanceMarkResponse, AttendanceRecordResponse
from app import crud

router = APIRouter(prefix="/attendance", tags=["attendance"])


def _record_to_response(r) -> AttendanceRecordResponse:
    return AttendanceRecordResponse(
        id=r.id,
        student_id=r.student_id,
        date=r.date,
        marked_at=r.marked_at,
        source=r.source,
        notes=r.notes,
        student_name=r.student.name if r.student else None,
        student_roll=r.student.student_id if r.student else None,
    )


@router.post("/mark", response_model=AttendanceMarkResponse)
def mark_attendance(data: AttendanceMark, db: Session = Depends(get_db)):
    """Mark attendance for a student (by DB id) for a given date. Default date is today."""
    att_date = data.date or date.today()
    student = crud.get_student(db, data.student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    existing = crud.get_attendance_record(db, data.student_id, att_date)
    if existing:
        return AttendanceMarkResponse(
            success=True,
            message="Already marked for this date",
            record=_record_to_response(existing),
        )
    record = crud.mark_attendance(
        db,
        student_id=data.student_id,
        att_date=att_date,
        source=data.source,
        notes=data.notes,
    )
    return AttendanceMarkResponse(
        success=True,
        message="Attendance marked",
        record=_record_to_response(record),
    )


@router.get("/records", response_model=List[AttendanceRecordResponse])
def list_attendance(
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End date (YYYY-MM-DD)"),
    student_ids: Optional[str] = Query(None, description="Comma-separated student DB IDs"),
    db: Session = Depends(get_db),
):
    """List attendance records in date range. Optionally filter by student IDs."""
    ids = None
    if student_ids:
        try:
            ids = [int(x.strip()) for x in student_ids.split(",") if x.strip()]
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid student_ids")
    records = crud.get_attendance_records(db, start_date, end_date, student_ids=ids)
    return [_record_to_response(r) for r in records]
