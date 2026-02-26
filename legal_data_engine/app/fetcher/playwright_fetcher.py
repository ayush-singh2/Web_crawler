from playwright.sync_api import sync_playwright


def fetch_with_playwright(url: str, timeout: int = 15000):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=timeout)
        page.wait_for_load_state("networkidle")

        html = page.content()
        browser.close()

    return html