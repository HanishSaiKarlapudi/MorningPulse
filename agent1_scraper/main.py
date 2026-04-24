"""
Agent 1 — Entry point.
Scrape LinkedIn → Filter → Classify → Upload to R2.
"""

import logging
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from shared.r2_client import upload_json
from agent1_scraper.scraper import scrape_linkedin
from agent1_scraper.filter import filter_and_score
from agent1_scraper.classifier import classify_posts

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s — %(message)s",
)
logger = logging.getLogger("morningpulse.agent1")


def run(date: str | None = None) -> list[dict]:
    """Execute the full Agent 1 pipeline.

    Args:
        date: Date key for R2 storage (default: today UTC).

    Returns:
        The classified items list (also uploaded to R2).
    """
    date = date or config.TODAY
    logger.info("═══ Agent 1 START — %s ═══", date)

    # Step 1 — Scrape LinkedIn
    raw_posts = scrape_linkedin()
    logger.info("Step 1 complete: %d raw posts scraped", len(raw_posts))

    # Upload raw_items.json
    upload_json(f"{date}/raw_items.json", raw_posts)

    # Step 2 — Filter & Score
    scored_posts = filter_and_score(raw_posts)
    logger.info("Step 2 complete: %d posts after filtering", len(scored_posts))

    # Step 3 — Classify
    classified_posts = classify_posts(scored_posts)
    logger.info("Step 3 complete: %d classified items", len(classified_posts))

    # Upload classified_items.json
    upload_json(f"{date}/classified_items.json", classified_posts)

    logger.info("═══ Agent 1 DONE — %d items uploaded ═══", len(classified_posts))
    return classified_posts


if __name__ == "__main__":
    run()
