"""Seed values shared by the SQL seed file and the in-memory demo mode."""

DEMO_USER = {
    "id": "00000000-0000-0000-0000-000000000001",
    "email": "demo@investlab.local",
    "name": "Demo Investor",
    "role": "INVESTOR",
}

INITIAL_CASH = 85200.00
STARTING_CASH = 100000.00

INITIAL_STOCKS = [
    {"symbol": "AAPL", "name": "Apple Inc.", "sector": "Technology", "price": 225.50, "previousClose": 223.10, "isActive": True},
    {"symbol": "MSFT", "name": "Microsoft Corp.", "sector": "Technology", "price": 420.75, "previousClose": 418.20, "isActive": True},
    {"symbol": "NVDA", "name": "NVIDIA Corp.", "sector": "Technology", "price": 138.20, "previousClose": 135.90, "isActive": True},
    {"symbol": "GOOGL", "name": "Alphabet Inc.", "sector": "Communication Services", "price": 176.30, "previousClose": 177.10, "isActive": True},
    {"symbol": "AMZN", "name": "Amazon.com Inc.", "sector": "Consumer Discretionary", "price": 201.40, "previousClose": 199.85, "isActive": True},
    {"symbol": "TSLA", "name": "Tesla Inc.", "sector": "Automotive / Clean Energy", "price": 248.90, "previousClose": 252.30, "isActive": True},
    {"symbol": "SPY", "name": "SPDR S&P 500 ETF", "sector": "Index ETF", "price": 590.10, "previousClose": 587.40, "isActive": True},
    {"symbol": "JNJ", "name": "Johnson & Johnson", "sector": "Healthcare", "price": 155.60, "previousClose": 154.95, "isActive": True},
]

INITIAL_HOLDINGS = [
    {"symbol": "AAPL", "shares": 10.0000, "averagePrice": 190.0000},
    {"symbol": "MSFT", "shares": 5.0000, "averagePrice": 380.0000},
    {"symbol": "SPY", "shares": 20.0000, "averagePrice": 550.0000},
]

INITIAL_TRADES = [
    {"id": "00000000-0000-0000-0000-000000000101", "type": "BUY", "symbol": "AAPL", "shares": 10.0000, "price": 190.00, "total": 1900.00, "executedAt": "2026-11-24T10:00:00Z"},
    {"id": "00000000-0000-0000-0000-000000000102", "type": "BUY", "symbol": "MSFT", "shares": 5.0000, "price": 380.00, "total": 1900.00, "executedAt": "2026-11-26T10:00:00Z"},
    {"id": "00000000-0000-0000-0000-000000000103", "type": "BUY", "symbol": "SPY", "shares": 20.0000, "price": 550.00, "total": 11000.00, "executedAt": "2026-11-28T10:00:00Z"},
]
