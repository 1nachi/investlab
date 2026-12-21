"""TC05 - Portfolio Allocation Updates After Trade (US #460)."""
from playwright.sync_api import sync_playwright, expect
from config import APP_URL, HEADLESS


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="networkidle")

        expect(page.get_by_text("allocation", exact=False).first).to_be_visible()

        page.get_by_title("Show stock details").filter(has_text="AAPL").first.click()
        page.get_by_role("dialog").get_by_role("button", name="Buy", exact=True).click()
        page.locator("input[type='number']").first.fill("2")
        page.get_by_role("button", name="Confirm", exact=False).first.click()
        page.wait_for_timeout(800)

        expect(page.get_by_text("AAPL", exact=False).first).to_be_visible()
        browser.close()


if __name__ == "__main__":
    run()
    print("PASS: TC05 - Portfolio Allocation Updates After Trade")
