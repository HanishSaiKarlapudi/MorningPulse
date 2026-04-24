"""
Agent 2 · Step 1 — Gemini-powered summarization.
Groups classified items by category and produces executive intelligence briefs.
"""

import json
import logging

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.gemini_client import generate

logger = logging.getLogger("morningpulse.summarizer")

CATEGORY_PROMPT = """You are a senior market analyst for Campus Cortex AI, an EdTech company. \
Below are {n} real posts from Reddit communities of teachers and EdTech professionals. \
Your job is to synthesize them into an executive intelligence brief. \
Return ONLY valid JSON with this exact shape: \
{{ "summary": "3-sentence executive summary — be specific, name products or complaints if mentioned", \
"key_insight": "One bold actionable insight starting with Key Insight:", \
"pain_points_list": ["specific pain point 1", "specific pain point 2", ...], \
"sources": ["url1", "url2", "url3"] }}. \
Posts:\n{formatted_posts}"""

HEADLINE_PROMPT = """Given these three intelligence summaries for an EdTech CEO — \
Competitor Updates: {competitor_updates}, \
User Pain Points: {user_pain_points}, \
Tech Trends: {tech_trends} — \
write a single punchy email subject line (max 12 words) that would make the CEO \
immediately want to open it. Make it specific and urgent, like a Quora digest. \
Reply with only the subject line, no quotes."""

CATEGORY_MAP = {
    "COMPETITOR_UPDATE": "competitor_updates",
    "USER_PAIN_POINT": "user_pain_points",
    "TECH_TREND": "tech_trends",
}

CATEGORY_LABELS = {
    "COMPETITOR_UPDATE": "Competitor Updates",
    "USER_PAIN_POINT": "User Pain Points",
    "TECH_TREND": "Tech Trends",
}


def _format_posts(items: list[dict]) -> str:
    """Format a list of posts into a numbered string for the prompt."""
    lines = []
    for i, item in enumerate(items, 1):
        body_preview = (item.get("body") or "")[:300]
        lines.append(f"{i}. [{item.get('source', 'LinkedIn')}] {item['title']}\n   {body_preview}\n   URL: {item['url']}")
    return "\n\n".join(lines)


def _parse_json_response(text: str) -> dict:
    """Extract JSON from a Gemini response, handling markdown code fences."""
    # Strip markdown code fences if present
    cleaned = text.strip()
    if cleaned.startswith("```"):
        # Remove first and last line (``` markers)
        lines = cleaned.split("\n")
        cleaned = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    return json.loads(cleaned)


def _empty_category_summary() -> dict:
    """Return placeholder summary when a category has zero items."""
    return {
        "summary": "No items found in this category for today.",
        "key_insight": "Key Insight: No data available — monitor this space tomorrow.",
        "pain_points_list": [],
        "sources": [],
        "count": 0,
    }


def summarize(classified_items: list[dict], date: str) -> dict:
    """Produce a full daily summary from classified items.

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

    for cat_key, items in groups.items():
        json_key = CATEGORY_MAP[cat_key]
        label = CATEGORY_LABELS[cat_key]

        if not items:
            logger.info("No items for %s — using empty placeholder", label)
            summaries[json_key] = _empty_category_summary()
            continue

        logger.info("Summarizing %d items for %s", len(items), label)
        formatted = _format_posts(items)
        prompt = CATEGORY_PROMPT.format(n=len(items), formatted_posts=formatted)

        try:
            response = generate(prompt, temperature=0.4)
            parsed = _parse_json_response(response)
            parsed["count"] = len(items)
            summaries[json_key] = parsed
        except (json.JSONDecodeError, Exception) as e:
            logger.error("Failed to parse summary for %s: %s", label, e)
            summaries[json_key] = _empty_category_summary()

    # Generate headline
    headline = "Your Morning Pulse — Market Intelligence Update"
    try:
        headline_prompt = HEADLINE_PROMPT.format(
            competitor_updates=summaries.get("competitor_updates", {}).get("summary", "N/A"),
            user_pain_points=summaries.get("user_pain_points", {}).get("summary", "N/A"),
            tech_trends=summaries.get("tech_trends", {}).get("summary", "N/A"),
        )
        headline = generate(headline_prompt, temperature=0.7)
        # Clean up any quotes
        headline = headline.strip('"\'')
    except Exception as e:
        logger.warning("Headline generation failed: %s — using default", e)

    daily_summary = {
        "date": date,
        "headline": headline,
        **summaries,
    }

    logger.info("Summary complete — headline: %s", headline)
    return daily_summary
