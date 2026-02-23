"""Excel report generation for attendance."""
from datetime import date
from pathlib import Path
from typing import List, Optional
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from app.config import settings
from app.models import AttendanceRecord


def generate_attendance_excel(
    records: List[AttendanceRecord],
    start_date: date,
    end_date: date,
    filename: Optional[str] = None,
) -> Path:
    """
    Generate an Excel file with attendance records.
    Returns path to the created file.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance"

    # Header
    headers = ["Date", "Student ID (Roll)", "Student Name", "Marked At", "Source", "Notes"]
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Side(style="thin")
    for col in range(1, len(headers) + 1):
        ws.cell(row=1, column=col).border = Border(top=thin, left=thin, right=thin, bottom=thin)

    for row_idx, rec in enumerate(records, 2):
        ws.cell(row=row_idx, column=1, value=rec.date.isoformat() if rec.date else "")
        ws.cell(row=row_idx, column=2, value=rec.student.student_id if rec.student else "")
        ws.cell(row=row_idx, column=3, value=rec.student.name if rec.student else "")
        ws.cell(row=row_idx, column=4, value=rec.marked_at.isoformat() if rec.marked_at else "")
        ws.cell(row=row_idx, column=5, value=rec.source or "")
        ws.cell(row=row_idx, column=6, value=rec.notes or "")

    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 18

    if not filename:
        filename = f"attendance_report_{start_date}_{end_date}.xlsx"
    if not filename.endswith(".xlsx"):
        filename += ".xlsx"
    filepath = settings.REPORTS_DIR / filename
    wb.save(filepath)
    return filepath
