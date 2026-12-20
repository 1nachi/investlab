"""TC07 - Reset Portfolio (Start over) to $100,000 (US #511)."""
from playwright.sync_api import sync_playwright, expect
from config import APP_URL, HEADLESS


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="networkidle")

        page.get_by_role("button", name="Start over", exact=False).first.click()
        page.get_by_role("button", name="Yes", exact=False).first.click()
        page.wait_for_timeout(1000)

        expect(page.get_by_text("$100,000.00", exact=False).first).to_be_visible()
        browser.close()


if __name__ == "__main__":
    run()
    print("PASS: TC07 - Reset Portfolio (Start over) to $100,000")
