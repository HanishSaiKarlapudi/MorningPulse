"""
Agent 1 · Step 3 — Gemini classification.
Classifies each post into COMPETITOR_UPDATE, USER_PAIN_POINT, or TECH_TREND.
Posts from competitor company pages are auto-labeled COMPETITOR_UPDATE (confidence 1.0).
"""

import re
import time
import logging

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from shared.gemini_client import generate

logger = logging.getLogger("morningpulse.classifier")

CLASSIFY_PROMPT = """You are a market intelligence classifier for Campus Cortex AI, an Indian EdTech startup. \
Classify the following LinkedIn post into exactly one category: COMPETITOR_UPDATE, USER_PAIN_POINT, or TECH_TREND. \
COMPETITOR_UPDATE = any mention of EdTech products, companies, or feature launches \
(especially: Class ON App, MyLeading Campus, Entrar, SpeakMonk.ai, EaseLearn AI). \
USER_PAIN_POINT = educators or institutions expressing frustration, unmet needs, or workflow problems. \
TECH_TREND = emerging technology being discussed in education contexts. \
Reply with ONLY: LABEL|confidence. \
Post: {title} — {body_snippet}"""

VALID_CATEGORIES = {"COMPETITOR_UPDATE", "USER_PAIN_POINT", "TECH_TREND"}


def _parse_response(text: str) -> tuple[str | None, float | None]:
    """Parse 'CATEGORY|0.xx' from Gemini's response."""
    match = re.search(r"(COMPETITOR_UPDATE|USER_PAIN_POINT|TECH_TREND)\|(\d+\.?\d*)", text)
    if match:
        return match.group(1), float(match.group(2))
    return None, None


def classify_posts(posts: list[dict]) -> list[dict]:
    """Classify each post using Gemini 1.5 Flash.

    Competitor company posts are auto-labeled COMPETITOR_UPDATE with confidence 1.0
    (no Gemini call needed). Only hashtag/keyword feed posts go through Gemini.
    Drops items with confidence < CONFIDENCE_THRESHOLD.

    Args:
        posts: Scored post dicts from the filter step.

    Returns:
        Classified list with added 'category', 'confidence', and
        'is_competitor_post' fields.
    """
    classified: list[dict] = []
    gemini_call_count = 0

    for i, post in enumerate(posts):
        is_competitor = post.get("is_competitor_post", False)

        # ── Auto-classify competitor posts ──
        if is_competitor:
            classified.append({
                **post,
                "category": "COMPETITOR_UPDATE",
                "confidence": 1.0,
                "is_competitor_post": True,
            })
            logger.debug("Auto-classified competitor post: %s", post["title"][:60])
            continue

        # ── Gemini classification for non-competitor posts ──
        body_snippet = post.get("body", "")[:300]
        prompt = CLASSIFY_PROMPT.format(
            title=post["title"],
            body_snippet=body_snippet,
        )

        try:
            response = generate(prompt, temperature=0.1)
            category, confidence = _parse_response(response)

            if category is None or confidence is None:
                logger.warning("Could not parse Gemini response for post %d: %s", i, response)
                continue

            if confidence < config.CONFIDENCE_THRESHOLD:
                logger.debug("Low confidence (%.2f) — skipping: %s", confidence, post["title"][:60])
                continue

            classified.append({
                **post,
                "category": category,
                "confidence": confidence,
                "is_competitor_post": False,
            })
            gemini_call_count += 1
        except Exception as e:
            logger.warning("Classification failed for post %d: %s", i, e)

        # Rate-limit to stay within Gemini free tier (15 RPM)
        if gemini_call_count > 0 and gemini_call_count % 14 == 0:
            logger.info("Rate-limit pause after %d Gemini calls…", gemini_call_count)
            time.sleep(62)

    auto_count = sum(1 for c in classified if c.get("is_competitor_post"))
    gemini_count = len(classified) - auto_count
    logger.info("Classified %d posts: %d auto (competitor), %d via Gemini (confidence ≥ %.2f)",
                len(classified), auto_count, gemini_count, config.CONFIDENCE_THRESHOLD)
    return classified
