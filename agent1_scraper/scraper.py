"""
Agent 1 · Step 1 — LinkedIn scraper.
Uses Playwright (headless Chromium) + BeautifulSoup to scrape:
  (1) Competitor company page posts
  (2) Hashtag/keyword public feeds

Requires linkedin_cookies.json from running linkedin_login.py once.
"""

import re
import json
import time
import logging
import hashlib
import os
from datetime import datetime, timezone

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

logger = logging.getLogger("morningpulse.scraper")

COOKIE_FILE = os.path.join(os.path.dirname(__file__), "..", "linkedin_cookies.json")


def _load_cookies() -> list[dict] | None:
    """Load saved LinkedIn session cookies if available."""
    if os.path.exists(COOKIE_FILE):
        with open(COOKIE_FILE, "r") as f:
            cookies = json.load(f)
        logger.info("Loaded %d cookies from %s", len(cookies), COOKIE_FILE)
        return cookies
    logger.warning("No cookie file found at %s — run 'python linkedin_login.py' first", COOKIE_FILE)
    return None


def _parse_relative_date(text: str) -> int:
    """Best-effort parse of LinkedIn relative timestamps like '2h', '1d', '3w'.
    Returns UTC unix timestamp."""
    now = time.time()
    text = text.strip().lower()

    match = re.search(r"(\d+)\s*(m|h|d|w|mo)", text)
    if match:
        value = int(match.group(1))
        unit = match.group(2)
        seconds_map = {"m": 60, "h": 3600, "d": 86400, "w": 604800, "mo": 2592000}
        return int(now - value * seconds_map.get(unit, 0))

    return int(now)


def _generate_url(text: str, source: str) -> str:
    """Generate a deterministic pseudo-URL for deduplication when real URL is missing."""
    hash_str = hashlib.md5(f"{source}:{text[:100]}".encode()).hexdigest()[:12]
    return f"https://linkedin.com/posts/{hash_str}"


def _scrape_with_playwright(urls: list[dict]) -> list[dict]:
    from playwright.sync_api import sync_playwright
    from bs4 import BeautifulSoup

    cookies = _load_cookies()
    if not cookies:
        logger.error("Cannot scrape LinkedIn without cookies. Run: python linkedin_login.py")
        return []

    posts = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=config.LINKEDIN_HEADERS["User-Agent"],
            viewport={"width": 1920, "height": 1080},
        )

        # Inject saved cookies for authenticated access
        context.add_cookies(cookies)
        page = context.new_page()

        for entry in urls:
            url = entry["url"]
            source = entry["source"]
            is_competitor = entry["is_competitor"]

            logger.info("Scraping: %s (%s)", source, url)
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
                # Wait a moment for JS rendering, then scroll
                page.wait_for_timeout(3000)
                for _ in range(3):
                    page.mouse.wheel(0, 1000)
                    page.wait_for_timeout(2000)

                html = page.content()
                soup = BeautifulSoup(html, "lxml")

                # LinkedIn post containers — try multiple known selectors
                post_elements = (
                    soup.select("div.feed-shared-update-v2") or
                    soup.select("div.occludable-update") or
                    soup.select("div[data-urn]") or
                    soup.select("article")
                )

                if not post_elements:
                    # Try broader content extraction
                    post_elements = soup.select("div.update-components-text")

                for el in post_elements:
                    # Extract post text
                    text_el = (
                        el.select_one("span.break-words") or
                        el.select_one("div.update-components-text") or
                        el.select_one("div.feed-shared-text") or
                        el.select_one("span[dir='ltr']")
                    )
                    text = text_el.get_text(strip=True) if text_el else ""
                    if not text or len(text) < 20:
                        continue

                    # Extract date
                    time_el = (
                        el.select_one("time") or
                        el.select_one("span.update-components-actor__sub-description") or
                        el.select_one("span.feed-shared-actor__sub-description")
                    )
                    time_text = time_el.get_text(strip=True) if time_el else ""
                    timestamp = _parse_relative_date(time_text) if time_text else int(time.time())

                    # Extract engagement counts
                    likes = 0
                    comments = 0
                    reaction_el = el.select_one("span.social-details-social-counts__reactions-count")
                    if reaction_el:
                        try:
                            likes = int(re.sub(r"[^\d]", "", reaction_el.get_text()))
                        except ValueError:
                            pass
                    comment_el = el.select_one("button.social-details-social-counts__comments")
                    if not comment_el:
                        comment_el = el.select_one("span.social-details-social-counts__comments")
                    if comment_el:
                        try:
                            comments = int(re.sub(r"[^\d]", "", comment_el.get_text()))
                        except ValueError:
                            pass

                    # Extract post URL — try multiple approaches
                    post_url = ""

                    # 1. Try data-urn on the element or parent
                    urn = el.get("data-urn") or ""
                    if not urn:
                        parent = el.find_parent(attrs={"data-urn": True})
                        if parent:
                            urn = parent.get("data-urn", "")
                    if urn and "activity:" in urn:
                        activity_id = urn.split("activity:")[-1].split(")")[0]
                        post_url = f"https://www.linkedin.com/feed/update/urn:li:activity:{activity_id}/"

                    # 2. Try anchor tags with feed/update or posts links
                    if not post_url:
                        link_el = (
                            el.select_one("a[href*='/feed/update/']") or
                            el.select_one("a[href*='/posts/']") or
                            el.select_one("a.app-aware-link[href*='linkedin.com']")
                        )
                        if link_el and link_el.get("href"):
                            href = link_el["href"]
                            if href.startswith("http"):
                                post_url = href.split("?")[0]  # Strip tracking params
                            elif href.startswith("/"):
                                post_url = f"https://www.linkedin.com{href}".split("?")[0]

                    # 3. Fallback: company page URL + hash (still better than completely fake)
                    if not post_url:
                        post_url = f"{url}#post-{hashlib.md5(text[:100].encode()).hexdigest()[:8]}"

                    posts.append({
                        "title": text[:120] + ("…" if len(text) > 120 else ""),
                        "body": text,
                        "url": post_url,
                        "source": source,
                        "timestamp": timestamp,
                        "upvotes": likes + comments,
                        "is_competitor_post": is_competitor,
                    })

                found = len([p for p in posts if p["source"] == source])
                logger.info("  → Found %d posts from %s", found, source)

            except Exception as e:
                logger.warning("Failed to scrape %s: %s", source, e)

            # Polite delay between pages
            time.sleep(3)

        browser.close()

    return posts


def _build_scrape_urls() -> list[dict]:
    """Build the list of URLs to scrape — competitors + hashtags."""
    urls = []

    # Competitor company pages
    for company_name, slug in config.LINKEDIN_COMPETITORS.items():
        urls.append({
            "url": f"https://www.linkedin.com/company/{slug}/posts/",
            "source": company_name,
            "is_competitor": True,
        })

    # Hashtag feeds
    for tag in config.LINKEDIN_HASHTAGS:
        clean = tag.lstrip("#")
        urls.append({
            "url": f"https://www.linkedin.com/feed/hashtag/{clean}/",
            "source": tag,
            "is_competitor": False,
        })

    return urls


def scrape_linkedin() -> list[dict]:
    """Scrape LinkedIn for competitor posts and hashtag feeds.

    Requires linkedin_cookies.json (run linkedin_login.py first).

    Returns:
        List of raw post dicts with keys:
        title, body, url, source, timestamp, upvotes, is_competitor_post
    """
    urls = _build_scrape_urls()
    logger.info("Scraping %d LinkedIn targets (%d competitors, %d hashtags)",
                len(urls),
                len(config.LINKEDIN_COMPETITORS),
                len(config.LINKEDIN_HASHTAGS))

    posts = _scrape_with_playwright(urls)
    logger.info("Scraping complete: %d posts total", len(posts))
    return posts
