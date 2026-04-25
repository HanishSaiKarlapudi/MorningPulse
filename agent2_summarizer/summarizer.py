"""
Agent 2 · Step 1 — Gemini-powered summarization.
Handles all 3 categories:
  - COMPETITOR_UPDATE → LinkedIn posts
  - USER_PAIN_POINT   → Reddit posts
  - TECH_TREND        → Reddit posts

Produces per-post summaries with accurate URL mapping.
"""

import json
import logging

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.gemini_client import generate, generate_json

logger = logging.getLogger("morningpulse.summarizer")

# ── Prompts: per-post summaries with correct URL mapping ──

COMPETITOR_PROMPT = """You are a market analyst for Campus Cortex AI, an Indian EdTech startup.
Below are {n} LinkedIn posts from competitor companies. Each post has an ID number.
Summarize EACH post individually in 1-2 concise sentences focusing on product launches, features, and competitive moves.
Also provide an overall key_insight and a list of notable competitive moves.

Return ONLY valid JSON:
{{ "items": [
    {{"id": 1, "summary": "1-2 sentence summary of post 1"}},
    {{"id": 2, "summary": "1-2 sentence summary of post 2"}}
  ],
  "key_insight": "One actionable insight for the CEO, starting with 'Key Insight:'",
  "pain_points_list": ["notable competitive move 1", "notable move 2"]
}}

Posts:
{posts}"""

PAINPOINT_PROMPT = """You are a market analyst for Campus Cortex AI, an Indian EdTech startup.
Below are {n} posts from educators and school staff expressing frustrations or unmet needs. Each post has an ID number.
Summarize EACH post individually in 1-2 concise sentences focusing on the specific pain point or frustration.
Also provide an overall key_insight and list of specific pain points.

Return ONLY valid JSON:
{{ "items": [
    {{"id": 1, "summary": "1-2 sentence summary of post 1"}},
    {{"id": 2, "summary": "1-2 sentence summary of post 2"}}
  ],
  "key_insight": "One actionable product opportunity, starting with 'Key Insight:'",
  "pain_points_list": ["specific pain point 1", "specific pain point 2"]
}}

Posts:
{posts}"""

TECHTREND_PROMPT = """You are a market analyst for Campus Cortex AI, an Indian EdTech startup.
Below are {n} posts discussing emerging technology in education. Each post has an ID number.
Summarize EACH post individually in 1-2 concise sentences focusing on the tech trend or innovation discussed.
Also provide an overall key_insight and list of emerging trends.

Return ONLY valid JSON:
{{ "items": [
    {{"id": 1, "summary": "1-2 sentence summary of post 1"}},
    {{"id": 2, "summary": "1-2 sentence summary of post 2"}}
  ],
  "key_insight": "One forward-looking insight, starting with 'Key Insight:'",
  "pain_points_list": ["emerging trend 1", "emerging trend 2"]
}}

Posts:
{posts}"""

HEADLINE_PROMPT = """You are writing an email subject for an EdTech CEO.
Based on this intelligence: {summary}
Write ONE punchy subject line (max 12 words). Be specific and urgent.
Reply with only the subject line, no quotes."""

CATEGORY_CONFIG = {
    "COMPETITOR_UPDATE": {
        "json_key": "competitor_updates",
        "label": "Competitor Updates",
        "prompt": COMPETITOR_PROMPT,
    },
    "USER_PAIN_POINT": {
        "json_key": "user_pain_points",
        "label": "User Pain Points",
        "prompt": PAINPOINT_PROMPT,
    },
    "TECH_TREND": {
        "json_key": "tech_trends",
        "label": "Tech Trends",
        "prompt": TECHTREND_PROMPT,
    },
}


def _extract_bodies(items: list[dict]) -> str:
    """Extract just the body text from posts — minimal tokens for Gemini."""
    parts = []
    for i, item in enumerate(items, 1):
        body = (item.get("body") or "")[:400]
        source = item.get("source", "Unknown")
        parts.append(f"{i}. [{source}] {body}")
    return "\n\n".join(parts)


def _parse_json_response(text: str) -> dict:
    """Extract JSON from a Gemini response, handling various formatting issues."""
    import re

    cleaned = text.strip()

    # Strip markdown code fences
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        # Remove first line (```json) and last line (```)
        end = -1 if lines[-1].strip().startswith("```") else len(lines)
        cleaned = "\n".join(lines[1:end])

    # Try direct parse first
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Try to extract JSON object with regex
    match = re.search(r'\{[\s\S]*\}', cleaned)
    if match:
        json_str = match.group(0)
        # Fix common issues: trailing commas before closing brackets
        json_str = re.sub(r',\s*([}\]])', r'\1', json_str)
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass

    # Last resort: build a minimal valid response from whatever we have
    summary_match = re.search(r'"summary"\s*:\s*"([^"]*(?:(?<=\\)"[^"]*)*)"', cleaned)
    insight_match = re.search(r'"key_insight"\s*:\s*"([^"]*(?:(?<=\\)"[^"]*)*)"', cleaned)
    summary = summary_match.group(1) if summary_match else cleaned[:300]
    insight = insight_match.group(1) if insight_match else "Key Insight: See full summary above."

    return {
        "items": [],
        "summary": summary,
        "key_insight": insight,
        "pain_points_list": [],
    }


def _build_items_with_urls(parsed: dict, source_items: list[dict]) -> list[dict]:
    """Map Gemini per-post summaries back to their real URLs.

    Each item in parsed["items"] has an "id" (1-indexed) that corresponds
    to the source_items list index. We attach the real url from the
    original scraped post.
    """
    gemini_items = parsed.get("items", [])
    result = []

    for gi in gemini_items:
        idx = gi.get("id", 0) - 1  # 1-indexed → 0-indexed
        summary_text = gi.get("summary", "")
        if not summary_text:
            continue

        # Get the real URL from the original scraped post
        if 0 <= idx < len(source_items):
            url = source_items[idx].get("url", "")
            source = source_items[idx].get("source", "")
        else:
            url = ""
            source = ""

        result.append({
            "summary": summary_text,
            "url": url,
            "source": source,
        })

    return result


def _fallback_items(source_items: list[dict]) -> list[dict]:
    """Build items from raw posts when Gemini fails — use title as summary."""
    result = []
    for item in source_items[:10]:
        title = item.get("title", "")
        body = (item.get("body") or "")[:150]
        summary = title if title else body
        if summary:
            result.append({
                "summary": summary,
                "url": item.get("url", ""),
                "source": item.get("source", ""),
            })
    return result


def _empty_category_summary() -> dict:
    """Return placeholder summary when a category has zero items."""
    return {
        "summary": "No items found in this category for today.",
        "key_insight": "Key Insight: No data available -- monitor this space tomorrow.",
        "pain_points_list": [],
        "items": [],
        "count": 0,
    }


def summarize(classified_items: list[dict], date: str) -> dict:
    """Produce a daily summary from classified items.

    Processes all 3 categories through Gemini with per-post summaries
    and accurate URL mapping from the original scraped data.

    Args:
        classified_items: The classified posts list from Agent 1.
        date: Date string for the report.

    Returns:
        Complete daily_summary dict ready for R2 upload.
    """
    # Group by category
    groups: dict[str, list[dict]] = {
        "COMPETITOR_UPDATE": [],
        "USER_PAIN_POINT": [],
        "TECH_TREND": [],
    }
    for item in classified_items:
        cat = item.get("category")
        if cat in groups:
            groups[cat].append(item)

    summaries: dict[str, dict] = {}

    # ── Summarize each category ──
    for cat_key, cat_cfg in CATEGORY_CONFIG.items():
        json_key = cat_cfg["json_key"]
        label = cat_cfg["label"]
        prompt_template = cat_cfg["prompt"]
        items = groups[cat_key]

        if not items:
            logger.info("No items for %s", label)
            summaries[json_key] = _empty_category_summary()
            continue

        logger.info("Summarizing %d items for %s", len(items), label)
        bodies = _extract_bodies(items)
        prompt = prompt_template.format(n=len(items), posts=bodies)

        try:
            response = generate_json(prompt, temperature=0.4)
            parsed = _parse_json_response(response)

            # Build per-post items with real URLs
            mapped_items = _build_items_with_urls(parsed, items)

            # Build an overall summary from the first 3 items
            if mapped_items:
                overall = " ".join([mi["summary"] for mi in mapped_items[:3]])
            else:
                overall = parsed.get("summary", "See individual items below.")

            parsed["items"] = mapped_items
            parsed["summary"] = overall
            parsed["count"] = len(items)

            summaries[json_key] = parsed
        except Exception as e:
            logger.error("%s summary failed: %s", label, e)
            # Fallback: use raw post titles/bodies with real URLs
            fallback = _fallback_items(items)
            summaries[json_key] = {
                "summary": " ".join([fi["summary"] for fi in fallback[:3]]),
                "key_insight": f"Key Insight: {len(items)} items collected — review manually.",
                "pain_points_list": [],
                "items": fallback,
                "count": len(items),
            }

    # ── Generate headline ──
    headline = "Your Morning Pulse -- Market Intelligence Update"
    # Build context from all available summaries
    headline_parts = []
    for key in ["competitor_updates", "user_pain_points", "tech_trends"]:
        s = summaries.get(key, {}).get("summary", "")
        if s and "No items found" not in s:
            headline_parts.append(s)

    if headline_parts:
        try:
            combined = " | ".join(headline_parts)[:500]
            headline_prompt = HEADLINE_PROMPT.format(summary=combined)
            headline = generate(headline_prompt, temperature=0.7)
            headline = headline.strip("\"'").strip()
        except Exception as e:
            logger.warning("Headline generation failed: %s -- using default", e)

    daily_summary = {
        "date": date,
        "headline": headline,
        **summaries,
    }

    logger.info("Summary complete -- headline: %s", headline)
    return daily_summary
