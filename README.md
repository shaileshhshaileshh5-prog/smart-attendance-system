# Smart Attendance System

A **FastAPI** backend for a Smart Attendance System with **webcam face recognition**, student registration, attendance marking, **SQLite** storage, **Excel** report generation, and **email** delivery with attachments.

## Features

- **Webcam face recognition**: Register a face per student and recognize from uploaded images (e.g. from webcam).
- **Student registration**: CRUD for students (roll, name, email, course).
- **Attendance marking**: Mark attendance by date; automatic marking when face is recognized.
- **SQLite**: All data stored in SQLite (`attendance.db`).
- **Excel reports**: Generate attendance reports for a date range and download as `.xlsx`.
- **Email with attachment**: Generate report and send it to an email address with the Excel file attached.

## Folder Structure

```
smart-attendance/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, CORS, routers
│   ├── config.py            # Settings (env, paths)
│   ├── database.py          # SQLAlchemy engine, session, init_db
│   ├── models.py            # Student, AttendanceRecord
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── crud.py              # DB operations (students, attendance)
│   ├── face_recognition/
│   │   ├── __init__.py
│   │   ├── detector.py      # Face matching
│   │   └── encoder.py       # Face encoding (128-d vector)
│   ├── routers/
│   │   ├── students.py      # /students - CRUD
│   │   ├── attendance.py    # /attendance - mark, list
│   │   ├── face.py          # /face - register, recognize
│   │   ├── reports.py       # /reports - generate, download
│   │   └── email.py         # /email - send report
│   └── services/
│       ├── report_service.py  # Excel generation
│       └── email_service.py  # SMTP send with attachment
├── uploads/                 # Optional uploads (created automatically)
├── reports/                 # Generated Excel files
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Create virtual environment and install dependencies

```bash
cd smart-attendance
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 2. (Optional) Configure environment

Copy `.env.example` to `.env` and set variables if you need email or different DB path:

```bash
copy .env.example .env
```

### 3. Run the server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: **http://localhost:8000/docs**

## API Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/students` | List students |
| POST | `/students` | Register student |
| GET | `/students/{id}` | Get student |
| PATCH | `/students/{id}` | Update student |
| DELETE | `/students/{id}` | Delete student |
| POST | `/face/register/{student_id}` | Register face (upload image) |
| POST | `/face/recognize` | Recognize face, optional mark attendance |
| POST | `/attendance/mark` | Mark attendance (body: student_id, date, source) |
| GET | `/attendance/records` | List records (start_date, end_date, student_ids) |
| POST | `/reports/generate` | Generate Excel report (start_date, end_date) |
| GET | `/reports/download/{filename}` | Download report file |
| POST | `/email/send-report` | Generate report and email with attachment |

## Workflow

1. **Register students**: `POST /students` with `student_id`, `name`, optional `email`, `course`.
2. **Register faces**: For each student, `POST /face/register/{student_id}` with an image (single face).
3. **Mark attendance**:  
   - **By face**: `POST /face/recognize` with webcam/image; optionally marks today’s attendance.  
   - **Manually**: `POST /attendance/mark` with `student_id` and `date`.
4. **Reports**: `POST /reports/generate` with date range → get download URL; or `POST /email/send-report` with `to_email` and date range to email the Excel.

## Face recognition

- Uses the `face_recognition` library (dlib). First run may download a small model.
- Encodings are stored as JSON in the DB. Only one encoding per student (from the register image).
- For production, use clear, front-facing face images and consider a dedicated frontend to capture frames from the webcam and send them to `/face/recognize` and `/face/register/{student_id}`.

## Email

Set in `.env`: `EMAIL_ENABLED=true`, `SMTP_USER`, `SMTP_PASSWORD`, and optionally `SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM_EMAIL`. For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833).

## License

MIT.
