
from playwright.sync_api import sync_playwright


def store_storage_state(path: str):
    """Created the storage state for Seek so a user will remain logged into the browser"""
    with sync_playwright() as p:
        args = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--disable-software-rasterizer"]
        browser = p.chromium.launch(headless=False, args=args, timeout=60000)
        context = browser.new_context()

        page = context.new_page()
        page.goto("https://www.seek.com.au/")

        page.pause()

        context.storage_state(path=path)
        browser.close()

if __name__ == "__main__":
    store_storage_state("storage_states/seek_storage_state.json")