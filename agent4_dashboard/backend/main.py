"""
Agent 4 — FastAPI backend.
Serves the dashboard API: GET /api/summary, POST /api/chat, POST /api/chat/category.
"""

import json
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


# ── Chatbot client (uses separate CHATBOT_KEY) ──

_chatbot_client = None

def _get_chatbot_client():
    """Lazily initialize a Gemini client using the CHATBOT_KEY."""
    global _chatbot_client
    if _chatbot_client is None:
        from google import genai
        api_key = config.CHATBOT_KEY or config.GEMINI_API_KEY
        _chatbot_client = genai.Client(api_key=api_key)
    return _chatbot_client


def _chatbot_generate(prompt: str, temperature: float = 0.3) -> str:
    """Generate a response using the chatbot's dedicated API key."""
    from google import genai
    client = _get_chatbot_client()
    response = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=1024,
        ),
    )
    return response.text.strip()


# ── Models ──

class ChatRequest(BaseModel):
    question: str
    context: dict | None = None


class ChatResponse(BaseModel):
    answer: str


CATEGORY_LABELS = {
    "competitor_updates": "Competitor Updates",
    "user_pain_points": "User Pain Points",
    "tech_trends": "Tech Trends",
}


class CategoryChatRequest(BaseModel):
    question: str
    category: str
    category_data: dict | None = None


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
        answer = _chatbot_generate(prompt, temperature=0.3)
        return ChatResponse(answer=answer)
    except Exception as e:
        logger.error("Chat generation failed: %s", e)
        raise HTTPException(status_code=500, detail="Failed to generate response")


@app.post("/api/chat/category", response_model=ChatResponse)
async def chat_category(req: CategoryChatRequest):
    """Answer questions scoped to a specific category's intelligence data.

    Uses the CHATBOT_KEY for API calls. The category_data is sent from
    the frontend so the AI only answers based on that drawer's data.
    """
    category = req.category
    label = CATEGORY_LABELS.get(category, category)

    # Use provided data or try to fetch from R2
    cat_data = req.category_data
    if cat_data is None:
        date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        key = f"{date}/daily_summary.json"
        try:
            full_summary = download_json(key)
            cat_data = full_summary.get(category, {})
        except Exception:
            cat_data = {}

    if not cat_data:
        return ChatResponse(
            answer=f"No data available for {label}. Please check back later."
        )

    context_str = json.dumps(cat_data, indent=2)

    prompt = (
        f"You are an AI assistant for Campus Cortex AI, an Indian EdTech startup. "
        f"You are answering questions about the '{label}' category of today's market intelligence.\n\n"
        f"Here is the data for this category:\n{context_str}\n\n"
        f"Rules:\n"
        f"- Answer ONLY based on the data above. Do not make up information.\n"
        f"- Be concise, specific, and actionable.\n"
        f"- If the question is unrelated to {label}, politely redirect.\n"
        f"- Use bullet points for lists.\n"
        f"- Keep answers under 150 words.\n\n"
        f"Question: {req.question}"
    )

    try:
        answer = _chatbot_generate(prompt, temperature=0.3)
        return ChatResponse(answer=answer)
    except Exception as e:
        logger.error("Category chat failed for %s: %s", category, e)
        raise HTTPException(status_code=500, detail="Failed to generate response")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "MorningPulse Dashboard"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

