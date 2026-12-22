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

        # The feedback card is the only section with a Dismiss button (the chat panel has none).
        card = page.locator("section").filter(has=page.get_by_role("button", name="Dismiss")).first
        expect(card).to_be_visible()
        expect(card).to_contain_text("AI coach")
        # Wait for Gemini feedback or the fallback message (the AI call times out after 10 s).
        expect(card).not_to_contain_text("Thinking about your trade", timeout=15000)
        browser.close()


if __name__ == "__main__":
    run()
    print("PASS: TC08 - AI Coach Feedback After Trade (with Fallback)")
