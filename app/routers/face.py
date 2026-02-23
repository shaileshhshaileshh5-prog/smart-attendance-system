"""Webcam face registration and recognition API."""
import io
import base64
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import numpy as np
from PIL import Image

from app.database import get_db
from app.schemas import FaceRegisterResponse, FaceRecognizeResponse, StudentResponse
from app.face_recognition.detector import FaceDetector
from app.face_recognition.encoder import encode_face_from_image
from app import crud

router = APIRouter(prefix="/face", tags=["face"])


def _image_to_array(content: bytes) -> np.ndarray:
    """Decode image bytes to RGB numpy array (H, W, 3)."""
    img = Image.open(io.BytesIO(content)).convert("RGB")
    return np.array(img)


def _student_to_response(s) -> StudentResponse:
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


@router.post("/register/{student_id}", response_model=FaceRegisterResponse)
def register_face(
    student_id: int,
    db: Session = Depends(get_db),
    image: UploadFile = File(..., description="Image containing single face (JPEG/PNG)"),
):
    """
    Register face for a student. Upload an image with a single clear face.
    The student must already exist (create via POST /students first).
    """
    student = crud.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    content = image.file.read()
    try:
        arr = _image_to_array(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image: {e}")
    encoding = encode_face_from_image(arr)
    if encoding is None:
        raise HTTPException(
            status_code=400,
            detail="No face detected or multiple faces. Please upload an image with one clear face.",
        )
    crud.set_student_face_encoding(db, student_id, encoding)
    student = crud.get_student(db, student_id)
    return FaceRegisterResponse(
        success=True,
        message="Face registered successfully",
        student=_student_to_response(student),
    )


@router.post("/recognize", response_model=FaceRecognizeResponse)
def recognize_and_mark(
    db: Session = Depends(get_db),
    image: UploadFile = File(..., description="Webcam/frame image to recognize"),
    mark_attendance: bool = True,
):
    """
    Recognize face from image and optionally mark attendance for today.
    Returns matched student and whether attendance was marked.
    """
    content = image.file.read()
    try:
        arr = _image_to_array(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image: {e}")
    detector = FaceDetector()
    encoding = detector.get_encoding_from_image(arr)
    if encoding is None:
        return FaceRecognizeResponse(
            success=False,
            message="No face detected in image.",
        )
    students_encodings = crud.get_students_with_encodings(db)
    matched_id = detector.find_matching_student_id(encoding, students_encodings)
    if matched_id is None:
        return FaceRecognizeResponse(
            success=False,
            message="Face not recognized. No matching student.",
        )
    student = crud.get_student(db, matched_id)
    if not student:
        return FaceRecognizeResponse(success=False, message="Student not found.")
    attended = False
    if mark_attendance:
        today = date.today()
        existing = crud.get_attendance_record(db, matched_id, today)
        if not existing:
            crud.mark_attendance(db, matched_id, today, source="webcam")
            attended = True
        else:
            attended = True  # already marked
    return FaceRecognizeResponse(
        success=True,
        message=f"Recognized: {student.name}",
        student=_student_to_response(student),
        attendance_marked=attended,
    )
