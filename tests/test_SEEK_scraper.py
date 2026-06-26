import types

import pytest

import protocol.external_apply as external_apply_mod
from contexts.helper import launch_browser, launch_playwright
from contexts.token_manager import TokenManager
from models.job_models import JobPreferences
from protocol.SEEK import SEEK

job_prefs = JobPreferences(
        job_position="Software Engineer",
        job_location="Sydney",
        date_posted=3,
        salary=100000,
    )

@pytest.mark.e2e
def test_seek_scrape_no_apply(monkeypatch):
    seek_storage_state = "src/storage_states/seek_storage_state.json"

    pw, browser = launch_playwright(headless=False)
    ctx = launch_browser(browser, seek_storage_state)

    try:

        seek = SEEK(
            ctx=ctx,
            token_manager=TokenManager("contop531@gmail.com"),
            job_preferences=job_prefs,
        )

        # disable applying function to speed up the process and don't actually apply
        monkeypatch.setattr(SEEK, "click_seek_quick_apply", lambda self: None)

        monkeypatch.setattr(SEEK, "apply_to_seek_job", lambda self, r, c: None)

        monkeypatch.setattr(
            SEEK,
            "click_seek_external_apply",
            lambda self, timeout_ms=5000: types.SimpleNamespace(close=lambda: None),
        )   

        monkeypatch.setattr(external_apply_mod, "apply_external", lambda *a, **k: None)

        # disable matcher service to scrape all the jobs
        monkeypatch.setattr(seek.matcher, "job_matching", lambda r, d: False)

        # force loop to stop after first iteration
        original_process_jobs = seek.process_jobs
        def one_round(*args, **kwargs):
            result = original_process_jobs(*args, **kwargs)
            return (result[0], True, result[2])
        monkeypatch.setattr(seek, "process_jobs", one_round)

        seek.scrape_and_apply()

    finally:
        try:
            ctx.close()
        except Exception:
            pass
        try:
            browser.close()
        except Exception:
            pass
        try:
            pw.stop()
        except Exception:
            pass
