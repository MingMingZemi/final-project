import random
import time

from playwright.sync_api import BrowserContext, sync_playwright

# Helper functions for Playwright browser management and simulating human-like delays


def launch_playwright(headless: bool = False):
    """Launch Playwright and start a Chromium browser instance."""
    pw = sync_playwright().start()
    browser = pw.chromium.launch(channel="chrome", headless=headless)
    return pw, browser


def launch_browser(browser: BrowserContext, storage_state: str) -> BrowserContext:
    """Create a new browser context with the given storage state."""
    ctx: BrowserContext = browser.new_context(
        storage_state=storage_state,
        viewport=None,
    )
    return ctx


def human_delay(min_sec=1, max_sec=2):
    """Sleep for a random duration between min_sec and max_sec to simulate human-like delays."""
    delay = random.uniform(min_sec, max_sec)
    time.sleep(delay)
