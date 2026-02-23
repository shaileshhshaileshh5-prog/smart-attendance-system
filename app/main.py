"""Smart Attendance System - FastAPI entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import students, attendance, face, reports, email


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create DB tables on startup."""
    init_db()
    yield
    # shutdown if needed


app = FastAPI(
    title=settings.APP_NAME,
    description="Webcam face recognition, student registration, attendance marking, Excel reports, and email delivery.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(students.router)
app.include_router(attendance.router)
app.include_router(face.router)
app.include_router(reports.router)
app.include_router(email.router)


@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "students": "/students",
            "attendance": "/attendance",
            "face": "/face",
            "reports": "/reports",
            "email": "/email",
        },
    }


@app.get("/health")
def health():
    return {"status": "ok"}
