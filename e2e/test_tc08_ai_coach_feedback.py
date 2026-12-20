"""TC08 - AI Coach Feedback After Trade with Fallback (US #465)."""
from playwright.sync_api import sync_playwright, expect
from config import APP_URL, HEADLESS


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="networkidle")

        page.get_by_title("Show stock details").filter(has_text="AAPL").first.click()
        page.get_by_role("dialog").get_by_role("button", name="Buy", exact=True).click()
        page.locator("input[type='number']").first.fill("1")
        page.get_by_role("button", name="Confirm", exact=False).first.click()
        page.wait_for_timeout(1500)

        expect(page.get_by_text("coach", exact=False).first).to_be_visible()
        browser.close()


if __name__ == "__main__":
    run()
    print("PASS: TC08 - AI Coach Feedback After Trade (with Fallback)")
