"""
Agent 1 · Step 3 — Gemini classification.
Classifies each post into COMPETITOR_UPDATE, USER_PAIN_POINT, or TECH_TREND.
Posts from competitor company pages are auto-labeled COMPETITOR_UPDATE (confidence 1.0).
Non-competitor posts are batch-classified in a single Gemini call to save quota.
"""

import re
import json
import time
import logging

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from shared.gemini_client import generate_json

logger = logging.getLogger("morningpulse.classifier")

BATCH_CLASSIFY_PROMPT = """You are a market intelligence classifier for Campus Cortex AI, an Indian EdTech startup.
Classify each of the following {n} posts into exactly one category:

COMPETITOR_UPDATE = mentions of EdTech products, companies, feature launches, or competitive moves.
USER_PAIN_POINT = educators expressing frustration, burnout, unmet needs, workflow problems, or administrative burden. Focus is on PEOPLE struggling.
TECH_TREND = discussions about emerging technology in education: AI tools, LMS platforms, screen time debates, coding/STEM programs, digital assessments, classroom tech adoption/rejection, AI policy. Focus is on TECHNOLOGY and its impact.

Return a JSON array of objects, one per post, with "id" (the post number) and "category" and "confidence" (0.0-1.0).
Example: [{{"id": 1, "category": "USER_PAIN_POINT", "confidence": 0.9}}, {{"id": 2, "category": "TECH_TREND", "confidence": 0.85}}]

Posts:
{posts}"""

VALID_CATEGORIES = {"COMPETITOR_UPDATE", "USER_PAIN_POINT", "TECH_TREND"}


def _format_posts_for_batch(posts: list[dict]) -> str:
    """Format posts for batch classification prompt."""
    lines = []
    for i, post in enumerate(posts, 1):
        body_snippet = (post.get("body") or "")[:200]
        source = post.get("source", "Unknown")
        lines.append(f"{i}. [{source}] {post['title'][:80]} -- {body_snippet}")
    return "\n\n".join(lines)


def _parse_batch_response(text: str) -> list[dict]:
    """Parse batch classification response from Gemini."""
    cleaned = text.strip()
    # Strip code fences
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        end = -1 if lines[-1].strip().startswith("```") else len(lines)
        cleaned = "\n".join(lines[1:end])

    try:
        results = json.loads(cleaned)
        if isinstance(results, list):
            return results
    except json.JSONDecodeError:
        pass

    # Try regex extraction
    match = re.search(r'\[[\s\S]*\]', cleaned)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    return []


def classify_posts(posts: list[dict]) -> list[dict]:
    """Classify each post using Gemini.

    Competitor company posts are auto-labeled COMPETITOR_UPDATE with confidence 1.0
    (no Gemini call needed). Non-competitor posts are batch-classified in one call.

    Args:
        posts: Scored post dicts from the filter step.

    Returns:
        Classified list with added 'category', 'confidence', and
        'is_competitor_post' fields.
    """
    classified: list[dict] = []
    non_competitor_posts: list[dict] = []

    for post in posts:
        is_competitor = post.get("is_competitor_post", False)

        if is_competitor:
            classified.append({
                **post,
                "category": "COMPETITOR_UPDATE",
                "confidence": 1.0,
                "is_competitor_post": True,
            })
        else:
            non_competitor_posts.append(post)

    auto_count = len(classified)
    logger.info("Auto-classified %d competitor posts", auto_count)

    if non_competitor_posts:
        # Batch classify — limit to top 50 by score to save tokens
        batch = non_competitor_posts[:50]
        logger.info("Batch classifying %d non-competitor posts via Gemini", len(batch))

        formatted = _format_posts_for_batch(batch)
        prompt = BATCH_CLASSIFY_PROMPT.format(n=len(batch), posts=formatted)

        try:
            response = generate_json(prompt, temperature=0.2)
            results = _parse_batch_response(response)

            # Map results back to posts
            for result in results:
                idx = result.get("id", 0) - 1  # 1-indexed to 0-indexed
                if 0 <= idx < len(batch):
                    category = result.get("category", "")
                    confidence = float(result.get("confidence", 0))

                    if category not in VALID_CATEGORIES:
                        continue
                    if confidence < config.CONFIDENCE_THRESHOLD:
                        continue

                    classified.append({
                        **batch[idx],
                        "category": category,
                        "confidence": confidence,
                        "is_competitor_post": False,
                    })

            gemini_count = len(classified) - auto_count
            logger.info("Batch classified %d posts from Gemini (%d passed confidence threshold)",
                       len(results), gemini_count)

        except Exception as e:
            logger.error("Batch classification failed: %s", e)
            # Fallback: classify all as pain points (most Reddit posts are)
            for post in batch[:20]:
                classified.append({
                    **post,
                    "category": "USER_PAIN_POINT",
                    "confidence": 0.7,
                    "is_competitor_post": False,
                })
            logger.warning("Used fallback classification for %d posts", min(20, len(batch)))

    total_comp = sum(1 for c in classified if c.get("category") == "COMPETITOR_UPDATE")
    total_pain = sum(1 for c in classified if c.get("category") == "USER_PAIN_POINT")
    total_tech = sum(1 for c in classified if c.get("category") == "TECH_TREND")
    logger.info("Final: %d classified — %d competitor, %d pain points, %d tech trends",
                len(classified), total_comp, total_pain, total_tech)
    return classified
