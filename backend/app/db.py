"""Data access layer.

Two implementations share the same interface:

* ``SupabaseRepository`` talks to the shared Supabase Postgres database.
* ``MemoryRepository`` is a local demo fallback used when no Supabase
  credentials are configured, so `docker compose up --build` works on day one.

Team members adding feature routers should use ``get_repository()`` and never
put database credentials in the frontend.
"""

from __future__ import annotations

import copy
import uuid
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any

import httpx

from .config import settings
from .seed import (
    DEMO_USER,
    INITIAL_CASH,
    INITIAL_HOLDINGS,
    INITIAL_STOCKS,
    INITIAL_TRADES,
    STARTING_CASH,
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _stock_view(stock: dict[str, Any]) -> dict[str, Any]:
    price = float(stock["price"])
    previous = float(stock["previousClose"] if "previousClose" in stock else stock["previous_close"])
    change = round(price - previous, 2)
    change_percent = round(change / previous * 100, 2) if previous else 0.0
    return {
        "symbol": stock["symbol"],
        "name": stock["name"],
        "sector": stock["sector"],
        "price": price,
        "previousClose": previous,
        "change": change,
        "changePercent": change_percent,
        "isActive": bool(stock.get("isActive", stock.get("is_active", True))),
    }


def _portfolio_view(state: dict[str, Any]) -> dict[str, Any]:
    stock_map = {s["symbol"]: s for s in state["stocks"]}
    holdings: list[dict[str, Any]] = []
    invested = 0.0
    cost_basis = 0.0

    for holding in state["holdings"]:
        stock = stock_map.get(holding["symbol"])
        current_price = float(stock["price"]) if stock else float(holding["averagePrice"])
        value = round(holding["shares"] * current_price, 2)
        cost = holding["shares"] * holding["averagePrice"]
        profit = round(value - cost, 2)
        profit_percent = round(profit / cost * 100, 2) if cost else 0.0
        holdings.append(
            {
                "symbol": holding["symbol"],
                "name": stock["name"] if stock else holding["symbol"],
                "shares": holding["shares"],
                "averagePrice": holding["averagePrice"],
                "currentPrice": current_price,
                "totalValue": value,
                "unrealizedPl": profit,
                "unrealizedPlPercent": profit_percent,
            }
        )
        invested += value
        cost_basis += cost

    # Total value = cash + holdings at current prices (AB#159).
    total_value = round(state["cash"] + invested, 2)
    total_return = round(total_value - state["startingCash"], 2)
    unrealized_pl = round(invested - cost_basis, 2)

    # Allocation (AB#164): each holding and the cash as a percentage of the total value.
    allocation = [
        {
            "label": h["symbol"],
            "name": h["name"],
            "value": h["totalValue"],
            "percent": round(h["totalValue"] / total_value * 100, 2) if total_value else 0.0,
        }
        for h in sorted(holdings, key=lambda item: item["totalValue"], reverse=True)
    ]
    cash = round(state["cash"], 2)
    allocation.append(
        {
            "label": "CASH",
            "name": "Cash",
            "value": cash,
            "percent": round(cash / total_value * 100, 2) if total_value else 0.0,
        }
    )
    return {
        "user": dict(state["user"]),
        "cash": round(state["cash"], 2),
        "startingCash": float(state["startingCash"]),
        "holdings": holdings,
        "investedValue": round(invested, 2),
        "costBasis": round(cost_basis, 2),
        "unrealizedPl": unrealized_pl,
        "unrealizedPlPercent": round(unrealized_pl / cost_basis * 100, 2) if cost_basis else 0.0,
        "totalValue": total_value,
        "allocation": allocation,
        "totalReturn": total_return,
        "totalReturnPercent": round(
            total_return / float(state["startingCash"]) * 100
            if state["startingCash"]
            else 0.0,
            2,
        ),
        "trades": copy.deepcopy(state["trades"][:20]),
    }


def _apply_trade(state: dict[str, Any], trade_type: str, symbol: str, shares: float) -> dict[str, Any]:
    """Apply a BUY/SELL to an in-memory state object and return the new trade."""

    if trade_type not in ("BUY", "SELL"):
        raise ValueError("type must be BUY or SELL")
    if shares <= 0:
        raise ValueError("shares must be greater than zero")

    stock = next(
        (
            s
            for s in state["stocks"]
            if s["symbol"] == symbol and s.get("isActive", s.get("is_active", True))
        ),
        None,
    )
    if stock is None:
        raise ValueError(f"unknown or inactive symbol: {symbol}")

    price = float(stock["price"])
    total = round(price * shares, 2)
    holdings = state["holdings"]
    index = next((i for i, h in enumerate(holdings) if h["symbol"] == symbol), None)

    if trade_type == "BUY":
        # Overspending check (AB#100): never spend more than the cash balance.
        if state["cash"] + 1e-9 < total:
            raise ValueError(
                f"insufficient cash: this order costs ${total:,.2f} "
                f"but your balance is ${state['cash']:,.2f}"
            )
        state["cash"] = round(state["cash"] - total, 2)
        if index is None:
            holdings.append(
                {"symbol": symbol, "shares": round(shares, 4), "averagePrice": round(price, 4)}
            )
        else:
            holding = holdings[index]
            new_shares = round(holding["shares"] + shares, 4)
            holding["averagePrice"] = round(
                (holding["shares"] * holding["averagePrice"] + total) / new_shares, 4
            )
            holding["shares"] = new_shares
    else:
        # Sell quantity check (AB#142): never sell more than the user owns.
        owned = holdings[index]["shares"] if index is not None else 0.0
        if owned <= 0:
            raise ValueError(f"insufficient shares: you do not own any {symbol}")
        if owned + 1e-9 < shares:
            raise ValueError(
                f"insufficient shares: you own {owned:g} {symbol} but tried to sell {shares:g}"
            )
        # Sell order (AB#137): cash grows by shares x price, the holding shrinks,
        # and the realised profit/loss is measured against the average buy price.
        realized_pl = round((price - holdings[index]["averagePrice"]) * shares, 2)
        holdings[index]["shares"] = round(holdings[index]["shares"] - shares, 4)
        state["cash"] = round(state["cash"] + total, 2)
        if holdings[index]["shares"] <= 0:
            holdings.pop(index)

    if trade_type == "BUY":
        realized_pl = None

    trade = {
        "id": str(uuid.uuid4()),
        "type": trade_type,
        "symbol": symbol,
        "shares": round(shares, 4),
        "price": price,
        "total": total,
        "realizedPl": realized_pl,
        "executedAt": _utc_now(),
    }
    state["trades"].insert(0, trade)
    return trade


class MemoryRepository:
    """Local demo repository; data lives in the backend process only."""

    def __init__(self) -> None:
        self._state: dict[str, Any] = {
            "stocks": copy.deepcopy(INITIAL_STOCKS),
            "user": copy.deepcopy(DEMO_USER),
            "cash": INITIAL_CASH,
            "startingCash": STARTING_CASH,
            "holdings": copy.deepcopy(INITIAL_HOLDINGS),
            "trades": copy.deepcopy(INITIAL_TRADES),
        }

    def mode(self) -> str:
        return "memory"

    def health(self) -> dict[str, Any]:
        return {
            "status": "ok",
            "db": self.mode(),
            "stocks": len(self._state["stocks"]),
            "note": "Demo mode: set SUPABASE_URL and SUPABASE_SERVICE_KEY to use Supabase.",
        }

    def list_stocks(self) -> list[dict[str, Any]]:
        return [_stock_view(s) for s in self._state["stocks"]]

    def get_user(self, user_id: str) -> dict[str, Any] | None:
        return dict(self._state["user"]) if self._state["user"]["id"] == user_id else None

    def reset_portfolio(self, user_id: str) -> dict[str, Any]:
        """Start over with the starting budget: no holdings and no trades."""
        self._state["cash"] = float(self._state["startingCash"])
        self._state["holdings"] = []
        self._state["trades"] = []
        return _portfolio_view(self._state)

    def get_portfolio(self, user_id: str) -> dict[str, Any]:
        return _portfolio_view(self._state)

    def get_owned_shares(self, user_id: str, symbol: str) -> float:
        holding = next((h for h in self._state["holdings"] if h["symbol"] == symbol), None)
        return float(holding["shares"]) if holding else 0.0

    def find_trade_by_order_id(self, user_id: str, client_order_id: str) -> dict[str, Any] | None:
        return next(
            (t for t in self._state["trades"] if t.get("clientOrderId") == client_order_id), None
        )

    def execute_trade(
        self,
        user_id: str,
        trade_type: str,
        symbol: str,
        shares: float,
        client_order_id: str | None = None,
    ) -> dict[str, Any]:
        # Atomic (AB#147): work on a copy and keep it only if the whole trade succeeded.
        draft = copy.deepcopy(self._state)
        trade = _apply_trade(draft, trade_type, symbol, shares)
        trade["clientOrderId"] = client_order_id
        self._state = draft
        return {"trade": trade, "portfolio": _portfolio_view(self._state)}


class SupabaseRepository:
    """Repository backed by Supabase PostgREST (service-role key, server-side)."""

    def __init__(self) -> None:
        self._base = f"{settings.supabase_url}/rest/v1"
        self._headers = {
            "apikey": settings.supabase_key,
            "Authorization": f"Bearer {settings.supabase_key}",
            "Content-Type": "application/json",
        }

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        payload: dict[str, Any] | None = None,
        prefer: str | None = None,
    ) -> Any:
        headers = dict(self._headers)
        if prefer:
            headers["Prefer"] = prefer
        response = httpx.request(
            method,
            f"{self._base}{path}",
            params=params,
            json=payload,
            headers=headers,
            timeout=10.0,
        )
        response.raise_for_status()
        return response.json() if response.content else None

    @staticmethod
    def _trade_from_row(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": row["id"],
            "type": row["type"],
            "symbol": row["symbol"],
            "shares": float(row["shares"]),
            "price": float(row["price"]),
            "total": float(row["total"]),
            "realizedPl": (
                float(row["realized_pl"]) if row.get("realized_pl") is not None else None
            ),
            "clientOrderId": row.get("client_order_id"),
            "executedAt": row["executed_at"],
        }

    def mode(self) -> str:
        return "supabase"

    def health(self) -> dict[str, Any]:
        try:
            rows = self._request("GET", "/stocks", params={"select": "symbol"})
            return {"status": "ok", "db": self.mode(), "stocks": len(rows or [])}
        except Exception as exc:  # noqa: BLE001 - surface DB problems in the health response
            return {"status": "degraded", "db": self.mode(), "error": str(exc)}

    def list_stocks(self) -> list[dict[str, Any]]:
        rows = self._request("GET", "/stocks", params={"select": "*", "order": "symbol.asc"})
        return [_stock_view(row) for row in rows or []]

    def get_user(self, user_id: str) -> dict[str, Any] | None:
        rows = self._request(
            "GET", "/users", params={"select": "*", "id": f"eq.{user_id}", "limit": 1}
        )
        return rows[0] if rows else None

    def _load_state(self, user_id: str) -> dict[str, Any]:
        profile = self.get_user(user_id)
        if profile is None:
            raise ValueError("user not found")

        portfolios = self._request(
            "GET", "/portfolios", params={"select": "*", "user_id": f"eq.{user_id}", "limit": 1}
        )
        if not portfolios:
            raise ValueError("portfolio not found")

        holdings = self._request(
            "GET", "/holdings", params={"select": "*", "user_id": f"eq.{user_id}"}
        )
        trades = self._request(
            "GET",
            "/trades",
            params={
                "select": "*",
                "user_id": f"eq.{user_id}",
                "order": "executed_at.desc",
                "limit": 20,
            },
        )
        return {
            "stocks": self._request("GET", "/stocks", params={"select": "*"}) or [],
            "user": profile,
            "cash": float(portfolios[0]["cash"]),
            "startingCash": float(portfolios[0]["starting_cash"]),
            "holdings": [
                {
                    "symbol": row["symbol"],
                    "shares": float(row["shares"]),
                    "averagePrice": float(row["average_price"]),
                }
                for row in holdings or []
            ],
            "trades": [self._trade_from_row(row) for row in trades or []],
        }

    def reset_portfolio(self, user_id: str) -> dict[str, Any]:
        """Start over with the starting budget: no holdings and no trades."""
        state = self._load_state(user_id)
        self._request("DELETE", "/holdings", params={"user_id": f"eq.{user_id}"})
        self._request("DELETE", "/trades", params={"user_id": f"eq.{user_id}"})
        self._request(
            "PATCH",
            "/portfolios",
            params={"user_id": f"eq.{user_id}"},
            payload={"cash": state["startingCash"], "updated_at": _utc_now()},
        )
        return self.get_portfolio(user_id)

    def get_portfolio(self, user_id: str) -> dict[str, Any]:
        return _portfolio_view(self._load_state(user_id))

    def get_owned_shares(self, user_id: str, symbol: str) -> float:
        rows = self._request(
            "GET",
            "/owned_shares",
            params={"select": "shares", "user_id": f"eq.{user_id}", "symbol": f"eq.{symbol}"},
        )
        return float(rows[0]["shares"]) if rows else 0.0

    def find_trade_by_order_id(self, user_id: str, client_order_id: str) -> dict[str, Any] | None:
        rows = self._request(
            "GET",
            "/trades",
            params={
                "select": "*",
                "user_id": f"eq.{user_id}",
                "client_order_id": f"eq.{client_order_id}",
                "limit": 1,
            },
        )
        return self._trade_from_row(rows[0]) if rows else None

    def _write_holdings(self, user_id: str, before: set[str], holdings: list[dict[str, Any]]) -> None:
        for removed_symbol in before - {h["symbol"] for h in holdings}:
            self._request(
                "DELETE",
                "/holdings",
                params={"user_id": f"eq.{user_id}", "symbol": f"eq.{removed_symbol}"},
            )
        for holding in holdings:
            self._request(
                "POST",
                "/holdings",
                params={"on_conflict": "user_id,symbol"},
                payload={
                    "user_id": user_id,
                    "symbol": holding["symbol"],
                    "shares": holding["shares"],
                    "average_price": holding["averagePrice"],
                },
                prefer="resolution=merge-duplicates",
            )

    def execute_trade(
        self,
        user_id: str,
        trade_type: str,
        symbol: str,
        shares: float,
        client_order_id: str | None = None,
    ) -> dict[str, Any]:
        state = self._load_state(user_id)
        snapshot = copy.deepcopy(state)
        trade = _apply_trade(state, trade_type, symbol, shares)

        try:
            self._request(
                "PATCH",
                "/portfolios",
                params={"user_id": f"eq.{user_id}"},
                payload={"cash": state["cash"], "updated_at": _utc_now()},
            )
            self._write_holdings(
                user_id, {h["symbol"] for h in snapshot["holdings"]}, state["holdings"]
            )
            row = {
                "user_id": user_id,
                "type": trade["type"],
                "symbol": trade["symbol"],
                "shares": trade["shares"],
                "price": trade["price"],
                "total": trade["total"],
            }
            if trade.get("realizedPl") is not None:
                row["realized_pl"] = trade["realizedPl"]
            if client_order_id:
                row["client_order_id"] = client_order_id
            inserted = self._request(
                "POST", "/trades", payload=row, prefer="return=representation"
            )
        except Exception:
            # Reliable trade execution (AB#147): if any step fails, put cash and
            # holdings back exactly as they were, so a failed trade changes nothing.
            self._request(
                "PATCH",
                "/portfolios",
                params={"user_id": f"eq.{user_id}"},
                payload={"cash": snapshot["cash"], "updated_at": _utc_now()},
            )
            self._write_holdings(
                user_id, {h["symbol"] for h in state["holdings"]}, snapshot["holdings"]
            )
            raise

        if inserted:
            # Use the row Supabase actually stored so the id and executed_at in
            # the response match the database.
            state["trades"][0] = self._trade_from_row(inserted[0])
        return {"trade": state["trades"][0], "portfolio": _portfolio_view(state)}


@lru_cache(maxsize=1)
def get_repository() -> MemoryRepository | SupabaseRepository:
    """Return one shared repository instance per process.

    The cache matters for demo mode: a new ``MemoryRepository`` would reset the
    seeded cash/holdings on every request, so trades would not persist.
    """
    if settings.supabase_url and settings.supabase_key:
        return SupabaseRepository()
    return MemoryRepository()
