"""Email sending with attachment support."""
import asyncio
from pathlib import Path
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

from app.config import settings


def _send_sync(to_email: str, subject: str, body: str, attachment_path=None) -> None:
    """Synchronous send using smtplib (run in thread for async)."""
    import smtplib
    msg = MIMEMultipart()
    msg["From"] = settings.SMTP_FROM_EMAIL or settings.SMTP_USER
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))
    if attachment_path is not None and Path(attachment_path).exists():
        with open(Path(attachment_path), "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f'attachment; filename="{Path(attachment_path).name}"',
        )
        msg.attach(part)
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        server.starttls()
        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)


async def send_email_with_attachment(
    to_email: str,
    subject: str,
    body: str,
    attachment_path=None,
) -> bool:
    """Send email with optional attachment. Returns True on success."""
    if not settings.EMAIL_ENABLED or not settings.SMTP_USER:
        return False
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(
        None,
        lambda: _send_sync(to_email, subject, body, attachment_path),
    )
    return True
