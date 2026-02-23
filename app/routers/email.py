"""Email report delivery API."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import EmailReportRequest, ReportResponse
from app import crud
from app.services.report_service import generate_attendance_excel
from app.services.email_service import send_email_with_attachment
from app.config import settings

router = APIRouter(prefix="/email", tags=["email"])


@router.post("/send-report", response_model=ReportResponse)
async def send_report_by_email(data: EmailReportRequest, db: Session = Depends(get_db)):
    """
    Generate attendance Excel report and send it to the given email as attachment.
    Requires SMTP to be configured (EMAIL_ENABLED=true, SMTP_USER, SMTP_PASSWORD).
    """
    if not settings.EMAIL_ENABLED or not settings.SMTP_USER:
        raise HTTPException(
            status_code=503,
            detail="Email is not configured. Set EMAIL_ENABLED, SMTP_USER, SMTP_PASSWORD in .env",
        )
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
    subject = data.subject or f"Attendance Report {data.start_date} to {data.end_date}"
    body = f"Please find the attendance report from {data.start_date} to {data.end_date} attached."
    ok = await send_email_with_attachment(
        to_email=data.to_email,
        subject=subject,
        body=body,
        attachment_path=filepath,
    )
    if not ok:
        raise HTTPException(status_code=500, detail="Failed to send email")
    return ReportResponse(
        success=True,
        message=f"Report sent to {data.to_email}",
        file_path=str(filepath.name),
    )
