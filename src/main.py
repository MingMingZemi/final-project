import sys

from rich.console import Console

from contexts.helper import launch_browser, launch_playwright
from contexts.jobgen_service import JobGenService
from contexts.token_manager import TokenManager
from models.job_models import JobPreferences
from protocol.Linkedin import Linkedin
from protocol.SEEK import SEEK

console = Console()

date_posted = 3

def main():

    if len(sys.argv) == 2:
        email = sys.argv[1]

    token_manager = TokenManager(email)
    jobgen_service = JobGenService(token_manager)

    # fetch user preferences via JobGen API
    console.print("-" * 80)
    console.print("Fetching preferences …")
    job_position, job_location, salary = jobgen_service.fetch_preferences()
    print(f"Preferences: {job_position} / {job_location} / ${salary}")
    if not job_position:
        console.print("ERROR: Could not fetch preferences - abort.")
        return

    console.print("-" * 80)
    console.print(f"Searching for: {job_position} / {job_location}  (≥ ${salary})")

    # launch Playwright browser
    # TODO: move this to a config file
    seek_storage_state = "storage_states/seek_storage_state.json"
    linkedin_storage_state = "storage_states/linkedin_storage_state.json"
    # TODO: make the browser headless in production
    pw, browser = launch_playwright(headless=False)
    job_preferences = JobPreferences(
        job_position=job_position,
        job_location=job_location,
        date_posted=date_posted,
        salary=salary,
    )

    try:
        ctx = launch_browser(browser, seek_storage_state)
        seek = SEEK(
            ctx=ctx, job_preferences=job_preferences, token_manager=token_manager
        )
        seek.scrape_and_apply()
    except Exception as e:
        console.print(f"An error occurred during SEEK scraping: {e}")
    finally:
        ctx.close()

    job_preferences = JobPreferences(
        job_position="Software Engineer",
        job_location=job_location,
        date_posted=date_posted,
        salary=0,
    )
    try:
        ctx = launch_browser(browser, linkedin_storage_state)
        linkedin = Linkedin(
            ctx=ctx, job_preferences=job_preferences, token_manager=token_manager
        )
        linkedin.scrape_and_apply()

    except Exception as e:
        console.print(f"An error occurred during LinkedIn scraping: {e}")
    finally:
        ctx.close()
        pw.stop()


if __name__ == "__main__":
    main()
