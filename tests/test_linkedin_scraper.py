import pytest

import protocol.external_apply as external_apply_mod
from contexts.helper import launch_browser, launch_playwright
from contexts.token_manager import TokenManager
from models.job_models import JobPreferences
from protocol.Linkedin import Linkedin

job_prefs = JobPreferences(
    job_position="Software Engineer",
    job_location="Sydney",
    date_posted=3,
    salary=100000,
)

@pytest.mark.e2e
def test_linkedin_scrape_no_apply(monkeypatch):
    storage_state = "src/storage_states/linkedin_storage_state.json"

    pw, browser = launch_playwright(headless=False)
    ctx = launch_browser(browser, storage_state)

    try:
        li = Linkedin(
            ctx=ctx,
            job_preferences=job_prefs,
            token_manager=TokenManager("contop531@gmail.com"),
        )

        # disable applying function to speed up the process and don't actually apply
        monkeypatch.setattr(Linkedin, "click_apply_button", lambda self, btn, easy: True)

        monkeypatch.setattr(Linkedin, "apply_to_linkedin_job", lambda self, r, c, f: None)

        monkeypatch.setattr(external_apply_mod, "apply_external", lambda *a, **k: None)

        # disable matcher service to scrape all the jobs
        monkeypatch.setattr(li.matcher, "job_matching", lambda r, d: False)

        # stop after one round to speed up
        original_process_jobs = li.process_jobs
        def one_round(total_jobs):
            result = original_process_jobs(total_jobs)
            return result
        monkeypatch.setattr(li, "process_jobs", one_round)

        monkeypatch.setattr(li, "handle_linkedin_pagination", lambda page_number: False)

        li.scrape_and_apply()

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
