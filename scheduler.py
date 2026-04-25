"""
MorningPulse — APScheduler entry point.
Runs the full pipeline (Agent 1 → Agent 2 → Agent 3) daily at 8:00 AM.
"""

import logging
from datetime import datetime, timezone
from apscheduler.schedulers.blocking import BlockingScheduler

from agent1_scraper.main import run as run_agent1
from agent2_summarizer.main import run as run_agent2
from agent3_email.main import run as run_agent3

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s — %(message)s",
)
logger = logging.getLogger("morningpulse.scheduler")


def daily_pipeline():
    """Execute the full 3-agent pipeline sequentially."""
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    logger.info("╔══════════════════════════════════════╗")
    logger.info("║  MorningPulse Pipeline — %s   ║", date)
    logger.info("╚══════════════════════════════════════╝")

    try:
        # Agent 1: Scrape + Filter + Classify
        run_agent1(date)

        # Agent 2: Summarize
        run_agent2(date)

        # Agent 3: Email digest
        run_agent3(date)

        logger.info("Pipeline complete at %s",
                     datetime.now(timezone.utc).isoformat())
    except Exception as e:
        logger.exception("Pipeline failed: %s", e)


def main():
    """Start the scheduler with a cron trigger at 8:00 AM daily."""
    scheduler = BlockingScheduler()
    scheduler.add_job(
        daily_pipeline,
        trigger="cron",
        hour=8,
        minute=0,
        id="morningpulse_daily",
        name="MorningPulse Daily Pipeline",
        misfire_grace_time=3600,  # Allow 1 hour grace for missed fires
    )
    logger.info("Scheduler started — pipeline will run daily at 08:00")
    logger.info("Press Ctrl+C to stop.")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")


if __name__ == "__main__":
    main()
