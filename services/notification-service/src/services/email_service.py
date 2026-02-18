"""
Email Service for Notification Delivery

Sends email notifications using SMTP.
"""

import logging
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending email notifications"""

    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.from_email = os.getenv("FROM_EMAIL", self.smtp_username)
        self.from_name = os.getenv("FROM_NAME", "Todo App Notifications")

    def send_reminder_email(
        self,
        to_email: str,
        task_title: str,
        task_id: str,
        reminder_time: datetime,
        message: Optional[str] = None
    ) -> bool:
        """
        Send a reminder email notification.

        Args:
            to_email: Recipient email address
            task_title: Title of the task
            task_id: Task ID
            reminder_time: When the reminder was scheduled
            message: Optional custom message

        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"⏰ Reminder: {task_title}"
            msg["From"] = f"{self.from_name} <{self.from_email}>"
            msg["To"] = to_email

            # Create plain text version
            text_body = self._create_text_body(task_title, task_id, reminder_time, message)

            # Create HTML version
            html_body = self._create_html_body(task_title, task_id, reminder_time, message)

            # Attach both versions
            part1 = MIMEText(text_body, "plain")
            part2 = MIMEText(html_body, "html")
            msg.attach(part1)
            msg.attach(part2)

            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                if self.smtp_username and self.smtp_password:
                    server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)

            logger.info(
                f"Reminder email sent successfully to {to_email} for task {task_id}",
                extra={"to_email": to_email, "task_id": task_id}
            )
            return True

        except Exception as e:
            logger.error(
                f"Failed to send reminder email: {str(e)}",
                extra={
                    "to_email": to_email,
                    "task_id": task_id,
                    "error": str(e)
                },
                exc_info=True
            )
            return False

    def _create_text_body(
        self,
        task_title: str,
        task_id: str,
        reminder_time: datetime,
        message: Optional[str]
    ) -> str:
        """Create plain text email body"""
        body = f"""
⏰ Task Reminder

{message or f"This is a reminder about your task: {task_title}"}

Task Details:
- Title: {task_title}
- Task ID: {task_id}
- Reminder Time: {reminder_time.strftime('%Y-%m-%d %H:%M:%S UTC')}

Don't forget to complete this task!

---
Todo App - Task Management System
"""
        return body.strip()

    def _create_html_body(
        self,
        task_title: str,
        task_id: str,
        reminder_time: datetime,
        message: Optional[str]
    ) -> str:
        """Create HTML email body"""
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px 10px 0 0;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
        }}
        .content {{
            background: #f9f9f9;
            padding: 30px;
            border-radius: 0 0 10px 10px;
        }}
        .task-box {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            margin: 20px 0;
        }}
        .task-title {{
            font-size: 18px;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 10px;
        }}
        .task-details {{
            color: #666;
            font-size: 14px;
        }}
        .task-details strong {{
            color: #333;
        }}
        .footer {{
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
        }}
        .emoji {{
            font-size: 48px;
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="header">
        <div class="emoji">⏰</div>
        <h1>Task Reminder</h1>
    </div>
    <div class="content">
        <p>{message or f"This is a reminder about your task:"}</p>

        <div class="task-box">
            <div class="task-title">{task_title}</div>
            <div class="task-details">
                <p><strong>Task ID:</strong> {task_id}</p>
                <p><strong>Reminder Time:</strong> {reminder_time.strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
            </div>
        </div>

        <p>Don't forget to complete this task!</p>
    </div>
    <div class="footer">
        <p>Todo App - Task Management System</p>
        <p>You're receiving this because you have a scheduled reminder.</p>
    </div>
</body>
</html>
"""
        return html.strip()


# Global email service instance
_email_service = None


def get_email_service() -> EmailService:
    """Get or create email service instance"""
    global _email_service
    if _email_service is None:
        _email_service = EmailService()
    return _email_service
