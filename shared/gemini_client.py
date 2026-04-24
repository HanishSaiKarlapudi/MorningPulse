"""
Google Gemini client — thin wrapper around the google-genai SDK.
"""

import logging
from google import genai

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

logger = logging.getLogger("morningpulse.gemini")

_client = None


def _get_client() -> genai.Client:
    """Lazily initialize the Gemini client."""
    global _client
    if _client is None:
        _client = genai.Client(api_key=config.GEMINI_API_KEY)
    return _client


def generate(prompt: str, temperature: float = 0.3) -> str:
    """Send a prompt to Gemini and return the text response.

    Args:
        prompt: The full prompt string.
        temperature: Sampling temperature (lower = more deterministic).

    Returns:
        The model's text response, stripped of leading/trailing whitespace.
    """
    client = _get_client()
    response = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=2048,
        ),
    )
    text = response.text.strip()
    logger.debug("Gemini response (%d chars): %s...", len(text), text[:120])
    return text


def generate_json(prompt: str, temperature: float = 0.3) -> str:
    """Send a prompt to Gemini with JSON output mode forced.

    Args:
        prompt: The full prompt string.
        temperature: Sampling temperature.

    Returns:
        The model's text response (should be valid JSON).
    """
    client = _get_client()
    response = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=2048,
            response_mime_type="application/json",
        ),
    )
    text = response.text.strip()
    logger.debug("Gemini JSON response (%d chars): %s...", len(text), text[:120])
    return text
