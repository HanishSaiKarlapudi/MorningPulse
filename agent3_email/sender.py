"""
Agent 3 — Email sender.
Supports Resend API (primary) with smtplib/Gmail fallback.
"""

import logging
import os

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

logger = logging.getLogger("morningpulse.sender")


def send_with_resend(subject: str, html: str) -> bool:
    """Send email using the Resend API.

    Returns:
        True if sent successfully, False otherwise.
    """
    try:
        import resend
        resend.api_key = config.RESEND_API_KEY

        result = resend.Emails.send({
            "from": config.EMAIL_FROM,
            "to": [config.EMAIL_TO],
            "subject": subject,
            "html": html,
        })
        logger.info("Email sent via Resend: %s", result.get("id", "ok"))
        return True
    except Exception as e:
        logger.error("Resend send failed: %s", e)
        return False


def send_with_smtp(subject: str, html: str) -> bool:
    """Fallback: send email using smtplib + Gmail app password.

    Requires SMTP_EMAIL and SMTP_APP_PASSWORD in env.

    Returns:
        True if sent successfully, False otherwise.
    """
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart

    smtp_email = os.getenv("SMTP_EMAIL", "")
    smtp_password = os.getenv("SMTP_APP_PASSWORD", "")

    if not smtp_email or not smtp_password:
        logger.error("SMTP credentials not configured")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = smtp_email
        msg["To"] = config.EMAIL_TO
        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(smtp_email, smtp_password)
            server.sendmail(smtp_email, config.EMAIL_TO, msg.as_string())

        logger.info("Email sent via SMTP/Gmail")
        return True
    except Exception as e:
        logger.error("SMTP send failed: %s", e)
        return False


def send_email(subject: str, html: str) -> bool:
    """Send email using Resend (primary) or SMTP (fallback).

    Returns:
        True if sent by either method.
    """
    if config.RESEND_API_KEY:
        return send_with_resend(subject, html)
    return send_with_smtp(subject, html)
