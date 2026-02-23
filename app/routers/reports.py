"""Excel report generation and download API."""
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ReportRequest, ReportResponse
from app import crud
from app.services.report_service import generate_attendance_excel
from app.config import settings

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("/generate", response_model=ReportResponse)
def generate_report(data: ReportRequest, db: Session = Depends(get_db)):
    """
    Generate Excel attendance report for date range.
    Returns file path and download URL.
    """
    if data.start_date > data.end_date:
        raise HTTPException(status_code=400, detail="start_date must be before end_date")
    records = crud.get_attendance_records(
        db,
        data.start_date,
        data.end_date,
        student_ids=data.student_ids,
    )
    filepath = generate_attendance_excel(
        records,
        data.start_date,
        data.end_date,
    )
    rel_path = filepath.relative_to(settings.BASE_DIR)
    return ReportResponse(
        success=True,
        message="Report generated",
        file_path=str(rel_path),
        download_url=f"/reports/download/{filepath.name}",
    )


@router.get("/download/{filename}")
def download_report(filename: str):
    """Download generated report by filename. Validates path is under REPORTS_DIR."""
    filepath = settings.REPORTS_DIR / filename
    if not filepath.exists() or not filepath.is_file():
        raise HTTPException(status_code=404, detail="Report not found")
    try:
        filepath.resolve().relative_to(settings.REPORTS_DIR.resolve())
    except ValueError:
        raise HTTPException(status_code=403, detail="Invalid path")
    return FileResponse(
        path=filepath,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
