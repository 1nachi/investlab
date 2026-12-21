"""TC04 - Buy Stock Using Max Button (US #513)."""
from playwright.sync_api import sync_playwright, expect
from config import APP_URL, HEADLESS


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="networkidle")

        page.get_by_title("Show stock details").filter(has_text="MSFT").first.click()
        page.get_by_role("dialog").get_by_role("button", name="Buy", exact=True).click()

        max_btn = page.get_by_role("button", name="Max", exact=False).first
        expect(max_btn).to_be_visible()
        max_btn.click()

        confirm_btn = page.get_by_role("button", name="Confirm", exact=False).first
        expect(confirm_btn).to_be_enabled()
        browser.close()


if __name__ == "__main__":
    run()
    print("PASS: TC04 - Buy Stock Using Max Button")
