"""AI coach: trade feedback from Gemini with a safe fallback (AB#190).

If no GEMINI_API_KEY is configured, or the AI call fails or is too slow, the trade
is already complete and the user sees a clear 'feedback unavailable' message plus
a simple rule-based tip, so the simulator keeps working without the AI.
"""

import os
from typing import Any

import httpx

from .coach_prompt import build_feedback_prompt, build_question_prompt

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


# --- Concept Q&A chat (AB#470) ---------------------------------------------------

QUESTION_UNAVAILABLE = "The AI coach can't answer right now. Please try again later."

# A few beginner concepts, so the chat still teaches something without the AI.
GLOSSARY = {
    "p/e": "P/E (price-to-earnings) ratio compares a share price with the company's yearly profit per share. "
    "A P/E of 20 means investors pay $20 for every $1 of yearly profit.",
    "diversif": "Diversification means spreading your money over several stocks or sectors, "
    "so one bad investment hurts less.",
    "dividend": "A dividend is a part of a company's profit that it pays to its shareholders, usually every quarter.",
    "etf": "An ETF is a fund that holds many stocks and trades like a single stock, "
    "for example an ETF that follows the S&P 500.",
    "market cap": "Market cap is the total value of a company's shares: share price times the number of shares.",
    "profit": "Unrealised profit/loss is the change in value of shares you still hold; "
    "realised profit/loss is locked in when you sell.",
}


def _glossary_answer(question: str) -> str | None:
    text = question.lower()
    return next((answer for key, answer in GLOSSARY.items() if key in text), None)


def answer_question(question: str) -> dict[str, Any]:
    """Answer a concept question with Gemini, or fall back to the built-in glossary."""
    try:
        return {"available": True, "source": "gemini", "answer": _ask_gemini(build_question_prompt(question))}
    except Exception:  # noqa: BLE001 - an AI problem must never break the page
        result: dict[str, Any] = {"available": False, "source": "fallback", "answer": QUESTION_UNAVAILABLE}
        tip = _glossary_answer(question)
        if tip:
            result["tip"] = tip
        return result
