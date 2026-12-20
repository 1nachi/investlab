"""TC03 - Prevent Overspending on Buy Order (US #513)."""
import requests
from playwright.sync_api import sync_playwright, expect
from config import APP_URL, API_URL, HEADLESS


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="networkidle")

        page.get_by_title("Show stock details").filter(has_text="SPY").first.click()
        page.get_by_role("dialog").get_by_role("button", name="Buy", exact=True).click()
        page.locator("input[type='number']").first.fill("10000")

        confirm_btn = page.get_by_role("button", name="Confirm", exact=False).first
        expect(confirm_btn).to_be_disabled()
        browser.close()

    resp = requests.post(
        f"{API_URL}/api/trades",
        json={"symbol": "SPY", "type": "BUY", "shares": 10000},
        timeout=10,
    )
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"


if __name__ == "__main__":
    run()
    print("PASS: TC03 - Prevent Overspending on Buy Order")
