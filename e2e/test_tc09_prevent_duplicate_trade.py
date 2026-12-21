"""TC09 - Prevent Duplicate Trade Execution (US #487)."""
import uuid
import requests
from config import API_URL


def run():
    order_id = str(uuid.uuid4())
    payload = {
        "symbol": "NVDA",
        "type": "BUY",
        "shares": 1,
        "clientOrderId": order_id,
    }

    r1 = requests.post(f"{API_URL}/api/trades", json=payload, timeout=10)
    assert r1.status_code in (200, 201), f"1st request failed: {r1.status_code} {r1.text}"

    r2 = requests.post(f"{API_URL}/api/trades", json=payload, timeout=10)
    assert r2.status_code == 200, f"2nd request expected 200, got {r2.status_code}"
    body = r2.json()
    assert body.get("duplicate") is True, f"Expected duplicate=True, got {body}"


if __name__ == "__main__":
    run()
    print("PASS: TC09 - Prevent Duplicate Trade Execution")
