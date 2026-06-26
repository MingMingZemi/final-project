import pytest

from contexts.helper import launch_browser, launch_playwright
from contexts.token_manager import TokenManager
from models.job_models import JobPreferences
from protocol.Linkedin import Linkedin


def disable_submit_button(linkedin_agent, monkeypatch):
    original_query_selector = linkedin_agent.page.query_selector
    original_locator = linkedin_agent.page.locator

    class DummyButton:
        def click(self):
            pass

    class DummyLocator:
        def count(self):
            return 1

    def custom_locator(selector, **kwargs):
        if selector == "h3.jpac-modal-header":
            return DummyLocator()
        return original_locator(selector, **kwargs)

    def custom_query_selector(selector):
        real_button = original_query_selector(selector)
        if selector == 'button[aria-label="Submit application"]':
            if real_button:
                return DummyButton()
            else:
                return None
        return real_button

    monkeypatch.setattr(linkedin_agent.page, "locator", custom_locator)
    monkeypatch.setattr(linkedin_agent.page, "query_selector", custom_query_selector)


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
    # test urls for linkedin easy apply
    "url",
    [
        "https://www.linkedin.com/jobs/view/4270988203/?alternateChannel=search&eBP=CwEAAAGYn2NfYCaXZLuY7vdZLpZK0ETnrc8QyK3AJ5fSR848EpH67B_1z3rlpqtRtGiu1E0CqUTuQYie8cmW1rutWolnk69y6cy0jTeDurkpYd2HvGymj8HxbxzkSIixW8RBotcRVOLRFYC3qDh7QuypjKkbGzvljo5lYMUxj88ytke5GbJtU-V2vWnT5BZYWDWJwftUBjbsCbZHq0cywz8U8nqqaB2Un7ytWThm5WqT0bVeeoqw92L-U49eN9KpTZIzxTk4qdDdaQhibwdkTk4yXP1SqBb_wMqgbV799AO-OG_jG3VnI2weOj4DLl1D9Bw0NyjCy9t6TCJMTZ5PLbQeFoMmWG1HJkifJkwMLdf23XcbBhmTLW_690wqNcP2vb5kcUfxuPuumKZ4o4qPq663eLyeAED1VSzWMYWVOKNOMGFI26aIjDX5l3W5_hiP3TBOW8wlkdE2uKviX8isixPtPn2yGgQSi8edgOM-ie6ynGuesISQfIltqJZz8RM0hOnYHFQ&refId=PVYCP%2FPhtic0%2Be0cWb24xw%3D%3D&trackingId=CyHt23%2Bjggy6sdcvBB%2B6KA%3D%3D",
        "https://www.linkedin.com/jobs/view/4268155648/?alternateChannel=search&eBP=CwEAAAGYn3ekIJd_lbxt1InH1lKRWXQbAUbt030m0X4BPbiY9wmM7xiJC4vsLIGygc2RMbeDKaL9psDeJcdiliusyvprj0NhBJOsM8gbNOZ-9mdfroXFVeX5INgwDl__A952gSvxdCiL5Vo3TtBPi0HE9G5mPvsFMbvHkEe4Tb2hgmOmmbS7qdYjGK1M78Ln9Zea2tlfqDBDDPUi_kKXq2LpvvUi1ZfNEEmmwImvvtyw7TyfpHODv4Q-ysH_urbaxAptJ5kCD8Do-VJeejvYbj0lRcmeJCCaKaWUG-f0Kd14Kls2hntU3i38leOMUlHEL_QIrdxe2JVkwNVLHNUtN0fzumCrcpGN_zokTF54KVcKGeeU2sGxTz44YBDTzGbrQuJANGDChzYPkfGfmjTLktVMqVVFNunqk80GPK49EYGeZquaWvYZlUPxDj6a6ecmUHjyyGPDwAmCsQfV-vRrR7PEhPn0UFwUJkmeCAcdGlRkJ_UlH3Mw8WP-Cz-10qh5erIPpu9dsgnz&refId=5MXF0IuQEktSQIi%2B37yxLg%3D%3D&trackingId=hKvXtYjt1m%2FOb403OI96XA%3D%3D",
        "https://www.linkedin.com/jobs/view/4278018252/?alternateChannel=search&eBP=CwEAAAGYn3ekILq8DD_kkKokOwqJrPZcMLt616Z7cG2saaYQt90Nj63HBFiQLI6bULFXG3DiO5eAzBLf0s5lWTLNZF2ugQUgtiI40Sfmz6BMIu-T0BGKn3WLWjgQ44Gz3j4OKJAM3o2L7U4ywf3PjUB0GPuZ9Hbxmv-dx9o8e1zw1Iev07xkApAcVk1QuzOguOPgUGJd4b98v4iVr6WBVRatUZxUlUhQPxmT6AUA17X24c-do8xg_5O-TON8iHzZTHTs6a9csnOE3QJqshvMqvmMYBouhMTJ8MwUUvkZ5aqcEEF_nts6PTyZaST09gy5K49Ue70gbxy7XGn44Db8oEI2u9AQwl4uPDpUT26ROmccg6ciAwWM3ibkuyo0IDVLIGr3iR1dQ0_5CU1q15QnE32sS8-nhp4N8buissr6Rt4oay-SqEnfqp55WANa-v6OlvZGjTXH3pyo-mEitJgzEuIwTXQ_AijrymhFUqS04GYmMcjE7OTjiw4LNsjS3brYoYR_QAj9Dv43Qgw&refId=5MXF0IuQEktSQIi%2B37yxLg%3D%3D&trackingId=IQ0sP%2FpE0OiK6j3rcmwYiQ%3D%3D",
        "https://www.linkedin.com/jobs/view/4277400816/?alternateChannel=search&eBP=CwEAAAGYn3ekIDq6WqPREh6kGUABMBPE0ZRHHw2OgDSTVVVNxBoIeTq4CuXaNN742ZdL-LTHhJpnz9V1MPUP0MQj22a3FRRj7Hba68lFLX0rmFXYLWN0FfDy-bsYIn1mp1aZOUZwNZAa9JWSnEIgaLSThOw5fRA9oxjPfQu5p6HBtH58uoEM7cwWczJAzXdLxIMeanK5h6LZAePS0hIym-SvHIULexMsnTs46pQUZWbgrZy_E1eBUrPvhGnn6BvNsUJjg3jOQe94rEPCsr55YMjJmVX147nflLv41ghg-ZmNxVVq2lzs1eW_mK_b41OUHsG7Vp2jqYBUactSqbKlNM-G7vpndZGmsUtYQ61YG34E-AKRYGNf1WR5FGOdJqk4VDIy1YAZKGL6M6puxXm8JP8FsUXH9aNWKohtW8JCJrHc0tQW5VOFY0aU5lP73w2zJuRVqdmcQNmUPR3cB7mIbApMZ7kWdc8YCM0yU_jl7cjJCwSppyEe_e5XnuGeaKxaDaoSEAEoBRr57APSlg&refId=5MXF0IuQEktSQIi%2B37yxLg%3D%3D&trackingId=BUbO468%2FSONo6hWdtBT6Gg%3D%3D",
    ],
)
def test_linkedin_form_filling(email, resume_path, cover_path, url, monkeypatch):
    pw, browser = launch_playwright(headless=False)
    ctx = launch_browser(browser, "src/storage_states/linkedin_storage_state.json")
    token_manager = TokenManager(email)
    job_preferences = JobPreferences(
        job_position="Financial Analyst",
        job_location="Sydney",
        date_posted="3",
        salary="80000",
    )
    linkedin_agent = Linkedin(ctx, job_preferences, token_manager)
    faq = linkedin_agent.jobgen_service.job_apply_faq()
    linkedin_agent.page.goto(url)
    linkedin_agent.page.locator("button#jobs-apply-button-id:visible").first.click()

    disable_submit_button(linkedin_agent, monkeypatch)
    linkedin_agent.page.pause()
    linkedin_agent.apply_to_linkedin_job(resume_path, cover_path, faq)
    ctx.close()
    pw.stop()
