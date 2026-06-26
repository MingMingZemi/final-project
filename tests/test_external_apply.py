import pytest

from contexts.helper import launch_browser, launch_playwright
from contexts.jobgen_service import JobGenService
from contexts.token_manager import TokenManager
from src.protocol.external_apply import apply_external


@pytest.fixture(scope="module")
def email():
    return "testjobgenai@gmail.com"


@pytest.fixture(scope="module")
def resume_path():
    return "https://21e5d0b1a2225698ef1158b1c6faf4a8.cdn.bubble.io/f1750054161315x709963129459849000/Test%20Resume%201.pdf"


@pytest.fixture(scope="module")
def cover_path():
    return "https://21e5d0b1c6faf4a8.cdn.bubble.io/f1750058232569x448402697947459800/Petra_Cover_Letter.pdf"


@pytest.fixture(scope="module")
def company():
    return "Test Company"


# set fake email for registration
@pytest.fixture(scope="module")
def fake_email():
    return "test_signup_user_123@example.com"


@pytest.mark.parametrize(
    # test urls for external apply
    "url",
    [
        "https://cba.wd3.myworkdayjobs.com/CommBank_Careers/job/Sydney-CBD-Area/XMLNAME-2025-26-CommBank-Summer-Intern-Program-Campaign_REQ240912-1?source=LinkedIn",
    ],
)
@pytest.mark.e2e
def test_apply_external_with_registration(
    monkeypatch, url, email, resume_path, cover_path, company, fake_email
):
    pw, browser = launch_playwright(headless=False)
    ctx = launch_browser(browser, "src/storage_states/linkedin_storage_state.json")

    monkeypatch.setattr(
        "src.protocol.external_apply.db_service.check_job_account_exists",
        lambda email, company: False,
    )
    monkeypatch.setattr(
        "src.protocol.external_apply.db_service.add_new_job_account",
        lambda email, password, company: None,
    )

    token_manager = TokenManager(email)
    jobgen_service = JobGenService(token_manager)
    faq = jobgen_service.job_apply_faq()

    page = ctx.new_page()
    page.goto(url)

    apply_external(
        company, fake_email, resume_path, cover_path, page, faq, jobgen_service
    )
    ctx.close()
    pw.stop()


@pytest.mark.parametrize(
    # test urls for external apply
    "url",
    [
        "https://cba.wd3.myworkdayjobs.com/CommBank_Careers/job/Sydney-CBD-Area/XMLNAME-2025-26-CommBank-Summer-Intern-Program-Campaign_REQ240912-1?source=LinkedIn",
    ],
)
@pytest.mark.e2e
def test_apply_external_with_login(
    monkeypatch, url, email, resume_path, cover_path, company
):
    pw, browser = launch_playwright(headless=False)
    ctx = launch_browser(browser, "src/storage_states/linkedin_storage_state.json")
    token_manager = TokenManager(email)
    jobgen_service = JobGenService(token_manager)
    faq = jobgen_service.job_apply_faq()

    page = ctx.new_page()
    page.goto(url)

    monkeypatch.setattr(
        "src.protocol.external_apply.db_service.check_job_account_exists",
        lambda email, company: True,
    )
    monkeypatch.setattr(
        "src.protocol.external_apply.db_service.add_new_job_account",
        lambda email, password, company: None,
    )

    apply_external(company, email, resume_path, cover_path, page, faq, jobgen_service)
    ctx.close()
    pw.stop()
