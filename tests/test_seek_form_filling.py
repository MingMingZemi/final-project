import pytest

import protocol.SEEK
from contexts.helper import launch_browser, launch_playwright
from contexts.token_manager import TokenManager
from models.job_models import JobPreferences
from protocol.SEEK import SEEK


@pytest.fixture(scope="module")
def email():
    return "testjobgenai@gmail.com"


@pytest.fixture(scope="module")
def resume_path():
    return "https://21e5d0b1a2225698ef1158b1c6faf4a8.cdn.bubble.io/f1750054161315x709963129459849000/Test%20Resume%201.pdf"


@pytest.fixture(scope="module")
def cover_path():
    return "https://21e5d0b1c6faf4a8.cdn.bubble.io/f1750058232569x448402697947459800/Petra_Cover_Letter.pdf"


@pytest.mark.parametrize(
    # test urls for seek quick apply
    "url",
    [
        "https://www.seek.com.au/job/86406342/apply?sol=7a31874b9dd68d4d8cb47599ecf72083b5f6f80c",
        "https://www.seek.com.au/job/86419909/apply?sol=1721af01a0bb49966501c6e23918bc83fa5def67",
        "https://www.seek.com.au/job/86411362/apply?sol=893700720f7f958f622d0e5a7d1b0f7c01e2d028",
        "https://www.seek.com.au/job/86410534/apply?sol=cb03d3a39f281faa8e382ac51cce0c81e7fb1da2",
    ],
)
def test_seek_form_filling(email, resume_path, cover_path, url, monkeypatch):
    # disable submit application
    monkeypatch.setattr(protocol.SEEK, "submit_application", lambda page: True)

    pw, browser = launch_playwright(headless=False)
    ctx = launch_browser(browser, "src/storage_states/seek_storage_state.json")
    token_manager = TokenManager(email)
    job_preferences = JobPreferences(
        job_position="Financial Analyst",
        job_location="Sydney",
        date_posted="3",
        salary="80000",
    )
    seek_agent = SEEK(ctx, token_manager, job_preferences)
    seek_agent.page.goto(url)
    seek_agent.apply_to_seek_job(resume_path, cover_path)
    ctx.close()
    pw.stop()
