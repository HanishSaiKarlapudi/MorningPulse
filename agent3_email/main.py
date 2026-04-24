"""
Agent 3 — Entry point.
Download daily summary → Build HTML email → Send.
"""

import logging
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from shared.r2_client import download_json
from agent3_email.email_builder import build_email
from agent3_email.sender import send_email

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s — %(message)s",
)
logger = logging.getLogger("morningpulse.agent3")


def run(date: str | None = None) -> bool:
    """Execute the full Agent 3 pipeline.

    Args:
        date: Date key for R2 storage (default: today UTC).

    Returns:
        True if email was sent successfully.
    """
    date = date or config.TODAY
    logger.info("═══ Agent 3 START — %s ═══", date)

    # Download daily summary from R2
    key = f"{date}/daily_summary.json"
    summary = download_json(key)
    logger.info("Downloaded daily summary for %s", date)

    # Build HTML email
    html = build_email(summary)
    logger.info("Email HTML built (%d chars)", len(html))

    # Send email with the headline as subject
    subject = summary.get("headline", f"Your Morning Pulse — {date}")
    success = send_email(subject, html)

    if success:
        logger.info("═══ Agent 3 DONE — email sent ═══")
    else:
        logger.error("═══ Agent 3 FAILED — email not sent ═══")

    return success


if __name__ == "__main__":
    run()
