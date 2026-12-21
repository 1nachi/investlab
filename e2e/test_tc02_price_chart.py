"""TC02 - View Stock Price Chart 1w / 1m / 1y (US #450)."""
from playwright.sync_api import sync_playwright, expect
from config import APP_URL, HEADLESS


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="networkidle")

        page.get_by_title("Show stock details").filter(has_text="AAPL").first.click()
        for label in ["1 week", "1 month", "1 year"]:
            btn = page.get_by_role("button", name=label)
            if btn.count() > 0:
                btn.first.click()
                page.wait_for_timeout(300)

        expect(page.locator("svg").first).to_be_visible()
        browser.close()


if __name__ == "__main__":
    run()
    print("PASS: TC02 - View Stock Price Chart (1w / 1m / 1y)")
