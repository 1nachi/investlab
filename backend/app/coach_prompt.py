"""Prompt for the AI coach trade feedback (AB#189)."""

from typing import Any


def build_feedback_prompt(trade: dict[str, Any], portfolio: dict[str, Any]) -> str:
    """Build a short, beginner-friendly prompt about the trade that was just made."""
    holdings = ", ".join(
        f"{h['symbol']} {h['shares']:g} shares (${h['totalValue']:,.2f})" for h in portfolio["holdings"]
    ) or "no holdings"
    action = "bought" if trade["type"] == "BUY" else "sold"
    lines = [
        "You are a friendly investing coach in an educational stock market simulator.",
        "The money is virtual. Never give real financial advice and never tell the user to buy or sell a specific stock.",
        f"The user just {action} {trade['shares']:g} shares of {trade['symbol']} at ${trade['price']:,.2f} "
        f"(total ${trade['total']:,.2f}).",
        f"Portfolio after the trade: cash ${portfolio['cash']:,.2f}, total value ${portfolio['totalValue']:,.2f}, "
        f"holdings: {holdings}.",
        "In at most 3 short sentences, explain one learning point about this trade, "
        "for example diversification, position size or cash reserve.",
    ]
    if trade.get("realizedPl") is not None:
        lines.insert(3, f"The sale realised a profit/loss of ${trade['realizedPl']:,.2f}.")
    return "\n".join(lines)


def build_question_prompt(question: str) -> str:
    """Prompt for the concept Q&A chat (AB#470): short, simple, on-topic answers."""
    return "\n".join(
        [
            "You are a friendly investing coach in an educational stock market simulator for beginners.",
            "The money is virtual. Never give real financial advice and never tell the user to buy or sell a specific stock.",
            "Answer only questions about investing and financial concepts. If the question is about anything else, "
            "politely say that you can only help with investing concepts.",
            "Answer in at most 4 short sentences, in simple language, with one small example if it helps.",
            f"Question: {question}",
        ]
    )
