"""TC10 - Invalid Sell Quantity Preserves State (US #487)."""
import requests
from config import API_URL


def run():
    before = requests.get(f"{API_URL}/api/portfolio", timeout=10).json()

    resp = requests.post(
        f"{API_URL}/api/trades",
        json={"symbol": "AAPL", "type": "SELL", "shares": 9999},
        timeout=10,
    )
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"

    after = requests.get(f"{API_URL}/api/portfolio", timeout=10).json()
    assert before["cash"] == after["cash"], "Cash changed after rejected sell!"


if __name__ == "__main__":
    run()
    print("PASS: TC10 - Invalid Sell Quantity Preserves State")
