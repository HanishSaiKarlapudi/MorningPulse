"""
MorningPulse — Centralized configuration.
All agents import from here to stay in sync.
"""

import os
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

# ── Date key used across all agents ──
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# ── LinkedIn ──
LINKEDIN_COMPETITORS = {
    "Class ON App": "classonapp",
    "MyLeading Campus": "myleading-campus",
    "Entrar": "entrar",
    "SpeakMonk": "speakmonk",
    "EaseLearn AI": "easelearn-ai",
}

LINKEDIN_HASHTAGS = [
    "#EdTech", "#teachertools", "#schoolmanagement",
    "#LMS", "#classroomAI", "#edtechindia",
]

# Realistic browser header for requests
LINKEDIN_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# ── Gemini ──
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash-lite"

# ── Reddit ──
REDDIT_SUBREDDITS = ["Teachers", "edtech", "K12"]
REDDIT_QUERIES = [
    "EdTech", "school management", "teacher tools", "LMS",
    "gradebook", "classroom AI", "grading", "student data",
]
REDDIT_HEADERS = {"User-Agent": "MorningPulse-bot/1.0"}

# ── Cloudflare R2 ──
R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID", "")
R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID", "")
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY", "")
R2_BUCKET_NAME = os.getenv("R2_BUCKET_NAME", "morningpulse")
R2_ENDPOINT_URL = f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com"

# ── Email ──
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
EMAIL_FROM = os.getenv("EMAIL_FROM", "pulse@yourdomain.com")
EMAIL_TO = os.getenv("EMAIL_TO", "ceo@campuscortex.ai")

# ── Dashboard ──
DASHBOARD_URL = os.getenv("DASHBOARD_URL", "http://localhost:5173")

# ── Chatbot ──
CHATBOT_KEY = os.getenv("CHATBOT_KEY", "")

# ── Scoring thresholds ──
RELEVANCE_THRESHOLD = 0.15          # Low bar — just filter out zero-engagement stale posts
CONFIDENCE_THRESHOLD = 0.65         # Gemini classification confidence floor
SCRAPE_WINDOW_HOURS = 168           # 7-day look-back (Reddit posts span weeks)
