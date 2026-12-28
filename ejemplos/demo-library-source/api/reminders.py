"""Daily job: emails a reminder two days before the return date. Who schedules it is not in this repository."""
import os
import smtplib
from email.message import EmailMessage

from api import data

SMTP_HOST = os.environ["SMTP_HOST"]


def send_reminders():
    with smtplib.SMTP(SMTP_HOST) as server:
        for email, title in data.loans_due_soon():
            message = EmailMessage()
            message["To"] = email
            message["From"] = "library@example.org"
            message["Subject"] = f"Return reminder: {title}"
            server.send_message(message)
