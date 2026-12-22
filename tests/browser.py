"""Optional check with Playwright and Chrome. Run from the repository root."""
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_http import ServiceTest


def check(url):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for width in [320, 390, 1280]:
            page = browser.new_page(viewport={"width": width, "height": 840})
            page.set_default_timeout(8000)
            page.goto(url)
            question, button, out = page.locator("#q"), page.locator("#go"), page.locator("#out")
            expect(out).to_contain_text("Estimated grade")
            expect(page.locator("#m")).to_contain_text("{")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

            pending = []
            page.route("**/api/predict", lambda route: pending.append(route))
            with page.expect_request("**/api/predict"):
                button.click()
            expect(button).to_be_disabled()
            question.fill("What is the capital city of Japan?")
            pending.pop().continue_()
            expect(button).to_be_enabled()
            expect(out).to_be_empty()
            page.unroute("**/api/predict")
            page.route("**/api/predict", lambda route: route.fulfill(status=503), times=1)
            button.click()
            expect(out).to_contain_text("try again")
            question.focus()
            page.keyboard.press("Tab")
            expect(button).to_be_focused()
            page.keyboard.press("Enter")
            expect(out).to_contain_text("Subject: gk")
            print(width, "analysis, edit during request and keyboard retry passed")
            page.close()
        browser.close()


if __name__ == "__main__":
    ServiceTest.setUpClass()
    try:
        check(f"http://127.0.0.1:{ServiceTest.server.server_port}/")
    finally:
        ServiceTest.tearDownClass()
