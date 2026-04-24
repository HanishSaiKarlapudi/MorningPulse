"""
Agent 2 — Entry point.
Download classified items → Summarize → Upload daily summary to R2.
"""

import logging
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from shared.r2_client import download_json, upload_json
from agent2_summarizer.summarizer import summarize

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s — %(message)s",
)
logger = logging.getLogger("morningpulse.agent2")


def run(date: str | None = None) -> dict:
    """Execute the full Agent 2 pipeline.

    Args:
        date: Date key for R2 storage (default: today UTC).

    Returns:
        The daily summary dict (also uploaded to R2).
    """
    date = date or config.TODAY
    logger.info("═══ Agent 2 START — %s ═══", date)

    # Step 1 — Download classified items from R2
    key = f"{date}/classified_items.json"
    classified_items = download_json(key)
    logger.info("Downloaded %d classified items", len(classified_items))

    # Step 2 — Summarize
    daily_summary = summarize(classified_items, date)

    # Step 3 — Upload daily summary
    upload_json(f"{date}/daily_summary.json", daily_summary)

    logger.info("═══ Agent 2 DONE — summary uploaded ═══")
    return daily_summary


if __name__ == "__main__":
    run()
