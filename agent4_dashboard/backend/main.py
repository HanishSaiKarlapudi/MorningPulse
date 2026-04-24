"""
Agent 4 — FastAPI backend.
Serves the dashboard API: GET /api/summary, POST /api/chat.
"""

import logging
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import config
from shared.r2_client import download_json
from shared.gemini_client import generate

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s — %(message)s",
)
logger = logging.getLogger("morningpulse.dashboard")

app = FastAPI(
    title="MorningPulse Dashboard API",
    description="Campus Cortex AI — Market Intelligence Dashboard",
    version="1.0.0",
)

# Allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Models ──

class ChatRequest(BaseModel):
    question: str
    context: dict | None = None


class ChatResponse(BaseModel):
    answer: str


# ── Endpoints ──

@app.get("/api/summary")
async def get_summary(date: str = Query(default="today")):
    """Fetch the daily summary for a given date.

    If date='today', uses current UTC date.
    """
    if date == "today":
        date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    key = f"{date}/daily_summary.json"
    try:
        summary = download_json(key)
        return summary
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"No summary found for {date}")
    except Exception as e:
        logger.error("Error fetching summary: %s", e)
        raise HTTPException(status_code=500, detail="Failed to fetch summary")


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Answer CEO questions using today's intelligence as context."""
    # If no context provided, fetch today's summary
    context = req.context
    if context is None:
        date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        key = f"{date}/daily_summary.json"
        try:
            context = download_json(key)
        except Exception:
            context = {"error": "No summary available for today"}

    import json
    context_str = json.dumps(context, indent=2)

    prompt = (
        "You are an AI assistant for Campus Cortex AI's CEO. "
        "You have access to today's market intelligence report. "
        "Answer the CEO's question based only on this data. "
        "Be concise and direct.\n\n"
        f"Context:\n{context_str}\n\n"
        f"Question: {req.question}"
    )

    try:
        answer = generate(prompt, temperature=0.3)
        return ChatResponse(answer=answer)
    except Exception as e:
        logger.error("Chat generation failed: %s", e)
        raise HTTPException(status_code=500, detail="Failed to generate response")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "MorningPulse Dashboard"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
