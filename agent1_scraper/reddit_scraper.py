"""
Agent 1 · Reddit scraper.
Uses the public Reddit JSON API (api.reddit.com) — no API key needed.
Searches r/Teachers, r/edtech, r/K12 for EdTech-related posts.
These posts feed USER_PAIN_POINT and TECH_TREND categories.
"""

import time
import logging
import requests
from datetime import datetime, timezone

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

logger = logging.getLogger("morningpulse.reddit_scraper")


def scrape_reddit() -> list[dict]:
    """Scrape Reddit for EdTech posts using the public JSON API.

    Searches each subreddit for each query keyword, sorted by newest.
    Deduplicates by post ID across all searches.

    Returns:
        List of raw post dicts with keys:
        title, body, url, source, timestamp, upvotes, is_competitor_post
    """
    seen_ids: set[str] = set()
    posts: list[dict] = []

    logger.info("Scraping Reddit: %d subreddits x %d queries",
                len(config.REDDIT_SUBREDDITS), len(config.REDDIT_QUERIES))

    for sub in config.REDDIT_SUBREDDITS:
        for query in config.REDDIT_QUERIES:
            time.sleep(3)  # Reddit rate limit: ~10 req/min for unauthenticated

            url = f"https://api.reddit.com/r/{sub}/search?q={query}&sort=new&limit=25&restrict_sr=on"
            try:
                res = requests.get(url, headers=config.REDDIT_HEADERS, timeout=15)

                # Retry once on 429
                if res.status_code == 429:
                    logger.info("Rate limited on r/%s q=%s — waiting 10s and retrying", sub, query)
                    time.sleep(10)
                    res = requests.get(url, headers=config.REDDIT_HEADERS, timeout=15)

                if res.status_code != 200:
                    logger.warning("Reddit %d for r/%s q=%s", res.status_code, sub, query)
                    continue

                data = res.json()
                children = data.get("data", {}).get("children", [])

                for item in children:
                    post = item.get("data", {})
                    post_id = post.get("id", "")

                    # Skip duplicates
                    if post_id in seen_ids:
                        continue
                    seen_ids.add(post_id)

                    title = post.get("title", "")
                    selftext = post.get("selftext", "")
                    body = f"{title}. {selftext}" if selftext else title

                    # Skip very short posts
                    if len(body) < 30:
                        continue

                    posts.append({
                        "title": title[:120] + ("..." if len(title) > 120 else ""),
                        "body": body,
                        "url": "https://reddit.com" + post.get("permalink", ""),
                        "source": f"r/{sub}",
                        "timestamp": int(post.get("created_utc", time.time())),
                        "upvotes": post.get("score", 0),
                        "is_competitor_post": False,
                    })

            except Exception as e:
                logger.warning("Failed r/%s q=%s: %s", sub, query, e)

        logger.info("  r/%s done — %d total posts so far", sub, len(posts))

    logger.info("Reddit scraping complete: %d unique posts", len(posts))
    return posts
