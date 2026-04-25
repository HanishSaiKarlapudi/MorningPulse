"""
Agent 1 · Step 2 — Filter and score.
Deduplicates by URL, drops stale posts, computes relevance score.
"""

import time
import logging

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

logger = logging.getLogger("morningpulse.filter")


def filter_and_score(posts: list[dict]) -> list[dict]:
    """Deduplicate, drop stale posts, and compute a relevance score.

    Scoring formula:
        recency  = 1 - (hours_since_posted / 48)   # 0..1, newer = higher
        final    = upvotes * 0.6 + recency * 0.4

    Keeps all posts where final_score > RELEVANCE_THRESHOLD.

    Args:
        posts: Raw post dicts from the scraper.

    Returns:
        Filtered + scored list, sorted by final_score descending.
    """
    now = time.time()
    cutoff = now - (config.SCRAPE_WINDOW_HOURS * 3600)

    # Deduplicate by URL
    seen_urls: set[str] = set()
    unique: list[dict] = []
    for p in posts:
        if p["url"] not in seen_urls:
            seen_urls.add(p["url"])
            unique.append(p)

    logger.info("After dedup: %d → %d posts", len(posts), len(unique))

    # Score and filter
    scored: list[dict] = []
    for p in unique:
        # Drop anything older than the window
        if p["timestamp"] < cutoff:
            continue

        hours_age = (now - p["timestamp"]) / 3600
        recency = max(0.0, 1.0 - (hours_age / config.SCRAPE_WINDOW_HOURS))
        final_score = round(p["upvotes"] * 0.6 + recency * 0.4, 4)

        if final_score > config.RELEVANCE_THRESHOLD:
            p["final_score"] = final_score
            scored.append(p)

    scored.sort(key=lambda x: x["final_score"], reverse=True)
    logger.info("After scoring/filtering: %d posts (threshold=%.2f)",
                len(scored), config.RELEVANCE_THRESHOLD)
    return scored
