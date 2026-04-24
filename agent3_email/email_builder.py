"""
Agent 3 — HTML email template builder.
Renders the daily_summary.json into a branded HTML email.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def _card_html(title: str, icon: str, data: dict) -> str:
    """Build one category card as an HTML block."""
    summary = data.get("summary", "No data available.")
    key_insight = data.get("key_insight", "")
    pain_points = data.get("pain_points_list", [])
    sources = data.get("sources", [])

    pain_html = ""
    if pain_points:
        items = "".join(f'<li style="margin-bottom:6px;color:#374151;">{p}</li>' for p in pain_points)
        pain_html = f"""
        <div style="margin-top:12px;">
            <p style="font-weight:600;color:#1f2937;margin-bottom:6px;">Key Pain Points:</p>
            <ul style="padding-left:20px;margin:0;">{items}</ul>
        </div>"""

    source_html = ""
    if sources:
        links = " &nbsp;·&nbsp; ".join(
            f'<a href="{s}" style="color:#6366f1;text-decoration:none;font-size:13px;">Source {i+1}</a>'
            for i, s in enumerate(sources[:3])
        )
        source_html = f'<div style="margin-top:12px;">{links}</div>'

    insight_html = ""
    if key_insight:
        insight_html = f"""
        <div style="background:#eef2ff;border-left:4px solid #6366f1;padding:12px 16px;
                     border-radius:0 8px 8px 0;margin-top:14px;">
            <p style="margin:0;color:#4338ca;font-weight:600;font-size:14px;">{key_insight}</p>
        </div>"""

    return f"""
    <div style="background:#ffffff;border-radius:12px;padding:24px;margin-bottom:16px;
                border:1px solid #e5e7eb;box-shadow:0 1px 3px rgba(0,0,0,0.06);">
        <div style="display:flex;align-items:center;margin-bottom:14px;">
            <span style="font-size:22px;margin-right:10px;">{icon}</span>
            <h2 style="margin:0;color:#1f2937;font-size:18px;font-weight:700;">{title}</h2>
        </div>
        <p style="color:#4b5563;line-height:1.6;margin:0;">{summary}</p>
        {insight_html}
        {pain_html}
        {source_html}
    </div>"""


def build_email(summary: dict) -> str:
    """Render a complete HTML email from a daily_summary dict.

    Args:
        summary: The daily_summary.json object.

    Returns:
        Full HTML string ready to send.
    """
    date = summary.get("date", "today")
    dashboard_url = config.DASHBOARD_URL

    cards = [
        _card_html("Competitor Updates", "🏢",
                    summary.get("competitor_updates", {})),
        _card_html("User Pain Points", "😤",
                    summary.get("user_pain_points", {})),
        _card_html("Tech Trends", "🚀",
                    summary.get("tech_trends", {})),
    ]

    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"></head>
<body style="margin:0;padding:0;background:#f3f4f6;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
<div style="max-width:640px;margin:0 auto;padding:24px 16px;">

    <!-- Banner -->
    <div style="background:linear-gradient(135deg,#6366f1 0%,#8b5cf6 50%,#a78bfa 100%);
                border-radius:16px;padding:32px 28px;text-align:center;margin-bottom:24px;">
        <p style="margin:0 0 4px;font-size:13px;color:rgba(255,255,255,0.8);letter-spacing:1.2px;
                  text-transform:uppercase;">Campus Cortex AI</p>
        <h1 style="margin:0;color:#ffffff;font-size:26px;font-weight:800;">
            ☀️ Your Morning Pulse
        </h1>
        <p style="margin:8px 0 0;color:rgba(255,255,255,0.9);font-size:15px;">{date}</p>
    </div>

    <!-- Category Cards -->
    {"".join(cards)}

    <!-- CTA -->
    <div style="text-align:center;margin:28px 0 16px;">
        <a href="{dashboard_url}"
           style="display:inline-block;background:linear-gradient(135deg,#6366f1,#8b5cf6);
                  color:#ffffff;text-decoration:none;padding:14px 36px;border-radius:10px;
                  font-weight:700;font-size:15px;letter-spacing:0.3px;
                  box-shadow:0 4px 14px rgba(99,102,241,0.4);">
            Open Full Dashboard →
        </a>
    </div>

    <!-- Footer -->
    <p style="text-align:center;color:#9ca3af;font-size:12px;margin-top:20px;">
        You're receiving this because you're subscribed to Morning Pulse by Campus Cortex AI.
        <a href="#" style="color:#9ca3af;text-decoration:underline;">Unsubscribe</a>
    </p>
</div>
</body>
</html>"""
