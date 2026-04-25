# MorningPulse — Campus Cortex AI Market Intelligence Engine

> Autonomous pipeline that runs daily at 8 AM, scraping LinkedIn for EdTech market intelligence and delivering executive briefs.

## Architecture

```
Agent 1 (Scraper)  →  R2 (raw_items.json, classified_items.json)
Agent 2 (Summarizer) → R2 (daily_summary.json)
Agent 3 (Email)    →  CEO inbox (HTML digest)
Agent 4 (Dashboard) → CEO browser (React + FastAPI)
Scheduler          →  APScheduler cron at 8:00 AM
```

## Quick Start

### 1. Install Dependencies

```bash
# Python (from project root)
pip install -r requirements.txt

# Playwright browser
python -m playwright install chromium

# Frontend (from agent4_dashboard/frontend)
cd agent4_dashboard/frontend
npm install
```

### 2. Configure Environment

```bash
cp .env.example .env
# Fill in: GEMINI_API_KEY, R2 credentials, RESEND_API_KEY, EMAIL_TO
```

### 3. Run the Pipeline Manually

```bash
# Run Agent 1 only
python -m agent1_scraper.main

# Run Agent 2 only (requires Agent 1 data in R2)
python -m agent2_summarizer.main

# Run Agent 3 only (requires Agent 2 data in R2)
python -m agent3_email.main
```

### 4. Start the Scheduler (Daily 8 AM)

```bash
python scheduler.py
```

### 5. Launch the Dashboard

```bash
# Terminal 1 — Backend
cd agent4_dashboard/backend
python main.py

# Terminal 2 — Frontend
cd agent4_dashboard/frontend
npm run dev
```

Dashboard: http://localhost:5173 | API: http://localhost:8000

## Data Sources (Agent 1)

**LinkedIn** via Playwright + BeautifulSoup:
- **Competitors**: Class ON App, MyLeading Campus, Entrar, SpeakMonk.ai, EaseLearn AI
- **Hashtags**: #EdTech, #teachertools, #schoolmanagement, #LMS, #classroomAI, #edtechindia

## JSON Contract

All files in R2 bucket `morningpulse`, keyed by date: `2026-04-24/raw_items.json`

| File | Shape |
|------|-------|
| `raw_items.json` | `[{ title, body, url, source, timestamp, upvotes, is_competitor_post }]` |
| `classified_items.json` | `[{ ...raw, final_score, category, confidence, is_competitor_post }]` |
| `daily_summary.json` | `{ date, headline, competitor_updates, user_pain_points, tech_trends }` |

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Scraping | Playwright + BeautifulSoup |
| LLM | Gemini 1.5 Flash (free tier) |
| Storage | Cloudflare R2 (boto3) |
| Email | Resend API |
| Backend | FastAPI + Uvicorn |
| Frontend | React + Tailwind CSS + Vite |
| Scheduler | APScheduler |
