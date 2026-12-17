"""AI coach: trade feedback from Gemini with a safe fallback (AB#190).

If no GEMINI_API_KEY is configured, or the AI call fails or is too slow, the trade
is already complete and the user sees a clear 'feedback unavailable' message plus
a simple rule-based tip, so the simulator keeps working without the AI.
"""

import os
from typing import Any

import httpx

from .coach_prompt import build_feedback_prompt

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
TIMEOUT_SECONDS = 10.0
UNAVAILABLE = "AI feedback is unavailable right now. Your trade was completed successfully."


def _rule_based_tip(trade: dict[str, Any], portfolio: dict[str, Any]) -> str:
    total = portfolio["totalValue"] or 1
    position = next((h for h in portfolio["holdings"] if h["symbol"] == trade["symbol"]), None)
    share = (position["totalValue"] / total * 100) if position else 0.0
    if share > 25:
        return f"{trade['symbol']} is now {share:.0f}% of your portfolio. Spreading money over several stocks lowers risk."
    if portfolio["cash"] / total < 0.1:
        return "Less than 10% of your portfolio is cash. Keeping some cash lets you react to new opportunities."
    return "Tip: compare each trade with your plan and keep any single stock to a modest share of the portfolio."


def _ask_gemini(prompt: str) -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    response = httpx.post(
        GEMINI_URL.format(model=model),
        params={"key": key},
        json={"contents": [{"parts": [{"text": prompt}]}]},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    text = response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    if not text:
        raise ValueError("empty AI answer")
    return text


def get_trade_feedback(trade: dict[str, Any], portfolio: dict[str, Any]) -> dict[str, Any]:
    """Return AI feedback, or the fallback message when the AI is unavailable."""
    try:
        message = _ask_gemini(build_feedback_prompt(trade, portfolio))
        return {"available": True, "source": "gemini", "message": message, "tradeId": trade["id"]}
    except Exception:  # noqa: BLE001 - any AI problem must fall back, never break the trade
        return {
            "available": False,
            "source": "fallback",
            "message": UNAVAILABLE,
            "tip": _rule_based_tip(trade, portfolio),
            "tradeId": trade["id"],
        }
