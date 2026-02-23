"""Student registration and management API."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Student
from app.schemas import StudentCreate, StudentUpdate, StudentResponse
from app import crud

router = APIRouter(prefix="/students", tags=["students"])


def _student_to_response(s: Student) -> StudentResponse:
    return StudentResponse(
        id=s.id,
        student_id=s.student_id,
        name=s.name,
        email=s.email,
        course=s.course,
        is_active=s.is_active,
        created_at=s.created_at,
        has_face_encoding=bool(s.face_encoding),
    )


@router.get("", response_model=List[StudentResponse])
def list_students(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db),
):
    """List all students with optional pagination."""
    students = crud.get_students(db, skip=skip, limit=limit, active_only=active_only)
    return [_student_to_response(s) for s in students]


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    """Get a student by ID."""
    student = crud.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return _student_to_response(student)


@router.post("", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(data: StudentCreate, db: Session = Depends(get_db)):
    """Register a new student (without face - use face register endpoint to add face)."""
    if crud.get_student_by_roll(db, data.student_id):
        raise HTTPException(status_code=400, detail="Student ID already exists")
    student = crud.create_student(db, data)
    return _student_to_response(student)


@router.patch("/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, data: StudentUpdate, db: Session = Depends(get_db)):
    """Update student details."""
    student = crud.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    student = crud.update_student(db, student, data)
    return _student_to_response(student)


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    """Delete a student and their attendance records."""
    if not crud.delete_student(db, student_id):
        raise HTTPException(status_code=404, detail="Student not found")
    return None
