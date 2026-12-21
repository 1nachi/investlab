"""TC01 - Open Stock Details Dialog (US #449)."""
from playwright.sync_api import sync_playwright, expect
from config import APP_URL, HEADLESS


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="networkidle")

        page.get_by_title("Show stock details").filter(has_text="AAPL").first.click()
        expect(page.get_by_text("Apple", exact=False).first).to_be_visible()
        expect(page.get_by_text("Technology", exact=False).first).to_be_visible()

        page.keyboard.press("Escape")
        browser.close()


if __name__ == "__main__":
    run()
    print("PASS: TC01 - Open Stock Details Dialog")
