import re
import time

from playwright.sync_api import BrowserContext, TimeoutError
from rich.console import Console

from contexts.db_services import DB_services
from contexts.form_filler.seek_apply_helper import (
    delete_resume,
    seek_form_fill,
    submit_application,
    upload_cover_letter,
    upload_resume,
)
from contexts.helper import human_delay
from contexts.jobgen_service import JobGenService
from contexts.matcher import Matcher
from contexts.scrape_and_apply_helper import print_job_info, safe_get_text
from contexts.token_manager import TokenManager
from models.job_models import JobError, JobPreferences
from protocol.external_apply import apply_external

console = Console()


class SEEK:
    BASE_URL = "https://www.seek.com.au"

    def __init__(
        self,
        ctx: BrowserContext,
        token_manager: TokenManager,
        job_preferences: JobPreferences
    ):
        # Initialize SEEK scraper with browser context, authentication, and user preferences
        self.ctx = ctx
        self.page = ctx.new_page()
        self.db_service = DB_services()
        self.jobgen_service = JobGenService(token_manager)
        self.email = token_manager.get_email()
        self.matcher = Matcher()
        self.job_preferences = job_preferences

    def scrape_and_apply(self):
        # Main orchestrator function that coordinates SEEK job searching, scraping, and application process
        """Scrape SEEK job listings and apply to them."""
        console.print("Launching browser and searching for jobs in SEEK")

        try:
            time.sleep(3)
            self.page, jobs_on_page = self.search_jobs()
            console.print(f"Found {jobs_on_page} matching ads.")

            job_count = 0

            while True:
                job_count, stop, _ = self.process_jobs(jobs_on_page, job_count)
                if stop:
                    break
                console.print(f"Processed {job_count}/{jobs_on_page}")

            console.print("-" * 80)
            console.print("Done.")
        except Exception as e:
            console.print(f"An error occurred: {e} ABORT")

    def search_jobs(self):
        # Navigate to SEEK job search page with user's specified criteria and return total job count
        """Search for jobs on SEEK based on position, location, date posted, and salary."""
        jp = self.job_preferences

        salary_filter = f"&salaryrange={jp.salary}-"
        full_url = (
            f"{SEEK.BASE_URL}/{jp.job_position.lower().replace(' ', '-')}"
            f"-jobs/in-{jp.job_location.replace(' ', '-')}"
            f"?sortmode=ListedDate&daterange={jp.date_posted}{salary_filter}"
        )
        print(full_url)
        self.page.goto(full_url, timeout=60_000, wait_until="domcontentloaded")
        time.sleep(3)

        self.page.locator('article[data-automation^="normalJob"]').first.wait_for(
            state="attached", timeout=15_000
        )
        try:
            count_span = self.page.locator('[data-automation^="totalJobsMessage"]').first
            count_span.wait_for(state="attached", timeout=10_000)
            total_jobs = re.sub(r"[^\d]", "", count_span.inner_text())
        except TimeoutError:
            total_jobs = "Unknown"
        print(f"{total_jobs} found")

        return self.page, total_jobs

    def process_jobs(self, total_jobs: int, job_count: int):
        # Iterate through job listings, extract data, and attempt to apply to matching positions
        """Scrape job listings and apply to them."""
        time.sleep(5)
        
        # Find all job cards on the current page (both normal and premium listings)
        job_cards = self.page.locator(
            "article[data-automation='normalJob'], article[data-automation='premiumJob']"
        ).all()
        console.print(f"Found {len(job_cards)} jobs on the page.")

        # Initialize counters to track application statistics
        quick_apply_jobs_count = 0
        external_application_jobs_count = 0
        skipped_jobs_count = 0
        job_list_url = self.page.url
        
        # Extract job links from all cards before processing to avoid stale element issues
        link_list = []
        for card in job_cards:
            job_link = SEEK.BASE_URL + card.locator("a").first.get_attribute("href")
            link_list.append(job_link)

        # Process each job link individually
        for link in link_list:
            job_count += 1

            console.print(
                f"[yellow]Checking job {job_count}/{total_jobs} for quick apply option...[/yellow]"
            )
            # Scrape detailed job information from the job page
            job_info = self.scrape_job_data(link)

            # Skip jobs that have already been applied to (duplicate prevention)
            if self.db_service.check_job_applied(job_info.get("description")):
                console.print(
                    f"[blue]Job {job_count}/{total_jobs} already applied - skipping[/blue]"
                )
                skipped_jobs_count += 1
                continue

            print_job_info(job_info)

            # Generate tailored resume and cover letter for this specific job
            job_id, resume_url, cover_url = self.jobgen_service.get_job_apply_data(
                job_info
            )
            print(f"Job ID: {job_id}")
            
            # Check if job requirements match the generated resume content
            if not self.matcher.job_matching(resume_url, job_info.get("description")):
                console.print(
                    f"[red]Job {job_count}/{total_jobs} does not match resume - skipping[/red]"
                )
                self.jobgen_service.job_apply_outcome(job_id, "Failed", "SEEK", JobError.ERR_MISSING_DATA.value)
                skipped_jobs_count += 1
                continue

            # Handle Quick Apply jobs (SEEK's streamlined application process)
            if job_info.get("has_quick_apply"):
                quick_apply_jobs_count += 1
                console.print(
                    f"[green]✅ Job {job_count}/{total_jobs} has quick apply option[/green]"
                )

                try:
                    # Navigate to Quick Apply form and complete application
                    self.click_seek_quick_apply()
                    self.apply_to_seek_job(resume_url, cover_url)
                except Exception as e:
                    console.print(f"Error: {e}")
                    console.print(f"[red]❌ Failed to apply to job {job_count}[/red]")
                    # Log application failure with appropriate error code
                    if e not in [er.value for er in JobError]:
                        self.jobgen_service.job_apply_outcome(
                            job_id, "Failed", "SEEK", "UNKNOWN"
                        )
                    self.jobgen_service.job_apply_outcome(job_id, "Failed", "SEEK", e)
                    skipped_jobs_count += 1
                    continue
            # Handle External Apply jobs (third-party company websites)
            else:
                external_application_jobs_count += 1
                console.print(
                    f"[yellow]✅ Job {job_count}/{total_jobs} does not have quick apply - switching to external apply[/yellow]"
                )

                try:
                    # Open external application page in popup window
                    popup_page = self.click_seek_external_apply()
                    time.sleep(15)  # Allow page to fully load
                    # Get FAQ responses for potential employer questions
                    faq = self.jobgen_service.job_apply_faq()
                    # Use external application handler for third-party sites
                    apply_external(
                        job_info.get("company"),
                        self.email,
                        resume_url,
                        cover_url,
                        popup_page,
                        faq=faq,
                        jobgen_service=self.jobgen_service
                    )
                except Exception as e:
                    console.print(f"Error: {e}")
                    console.print(f"[red]❌ Failed to apply to job {job_count}[/red]")
                    # Normalize error codes for consistent logging
                    if e not in [er.value for er in JobError]:
                        e = JobError.ERR_UNKNOWN.value

                    self.jobgen_service.job_apply_outcome(job_id, "Failed", "SEEK", e)
                    skipped_jobs_count += 1
                    continue
                finally:
                    # Clean up popup window and return focus to main page
                    human_delay()
                    if popup_page:
                        popup_page.close()
                        self.page.bring_to_front()

            # Record successful application
            self.jobgen_service.job_apply_outcome(job_id, "Applied", "SEEK", "")


        # Display application statistics summary
        console.print("\n[blue]📊 Summary:[/blue]")
        console.print(f"[green]Jobs with quick apply: {quick_apply_jobs_count}[/green]")
        console.print(
            f"[yellow]Jobs with external application: {external_application_jobs_count}[/yellow]"
        )
        console.print(
            f"[red]Jobs skipped (already applied): {skipped_jobs_count}[/red]"
        )
        
        # Clean up applied jobs from SEEK's "My Activity" section
        self.delete_applied_jobs()
        
        # Navigate back to job listing page for pagination
        self.page.goto(job_list_url, timeout=30_000, wait_until="domcontentloaded")
        next_button = self.page.locator("a[aria-label='Next']").first
        human_delay()
        
        # Check if there are more pages of job results to process
        if next_button.count() > 0 and next_button.get_attribute("aria-hidden") == "false":
            next_button.click()
            return job_count, False, []  # Continue processing (more pages available)

        return job_count, True, []  # Stop processing (no more pages)

    def scrape_job_data(self, job_link):
        # Extract complete job information including title, company, location, salary, and application type
        """Scrape job data from a SEEK job link."""
        # Open a new page (tab) to scrape the job detail
        self.page.goto(job_link, timeout=60_000)

        has_quick_apply = self.check_quick_apply()
        print(f"Quick apply available: {has_quick_apply}")
        title = safe_get_text(self.page, "[data-automation='job-detail-title']")
        company = safe_get_text(self.page, "[data-automation='advertiser-name']")
        location = safe_get_text(self.page, "[data-automation^='job-detail-location']")
        description = safe_get_text(self.page, "div[data-automation='jobAdDetails']")
        description = (
            re.sub(r"\s+", " ", description.strip()) if description else "Unknown"
        )

        salary = safe_get_text(
            self.page, "span[data-automation='job-detail-salary'] span"
        )
        if salary != "Unknown":
            salary = " ".join(salary.strip().split())

        # self.page.close()

        return {
            "title": title,
            "company": company,
            "location": location,
            "salary": salary,
            "description": description,
            "link": job_link,
            "job_url_id": self.extract_job_url_id(job_link),
            "has_quick_apply": has_quick_apply,
            "platform": "Seek",
        }

    def extract_job_url_id(self, link: str):
        # Parse SEEK job URL to extract unique job identifier for tracking purposes
        """Extract the job URL ID from the SEEK job link."""
        m = re.search(r"/job/(\d{6,})", link)
        return m.group(1) if m else None

    def check_quick_apply(self):
        # Detect if job listing has Quick Apply functionality by scanning for relevant buttons
        """Check if the job has a Quick Apply button."""
        buttons = self.page.locator("button, a")
        for i in range(buttons.count()):
            el = buttons.nth(i)
            text = (el.text_content() or "").lower()
            data_attr = el.get_attribute("data-automation") or ""
            if "quick apply" in text or "easy apply" in text:
                return True
            if re.search(r"(quick-apply)", data_attr, re.IGNORECASE):
                return True

        return False

    def click_seek_external_apply(self, timeout_ms: int = 5_000):
        # Click external apply button and handle popup window for third-party application sites
        """Click the Seek Apply button and return the popup page if it opens."""

        apply_selector = "a[data-automation='job-detail-apply']"
        btn = self.page.locator(apply_selector).first
        if not btn:
            raise Exception(JobError.ERR_ELEMENT_NOT_FOUND.value)
        btn.wait_for(state="visible", timeout=timeout_ms)
        try:
            with self.page.expect_popup(timeout=timeout_ms) as pop_ctx:
                btn.scroll_into_view_if_needed()
                btn.click()
            return pop_ctx.value
        except TimeoutError:
            raise Exception(JobError.ERR_SITE_TIMEOUT.value)

    def click_seek_quick_apply(self, timeout_ms: int = 5_000):
        # Click Quick Apply button to initiate SEEK's streamlined application process
        """Click the Quick Apply button and return the popup page if it opens."""

        apply_selector = "a:has-text('apply')"
        btn = self.page.locator(apply_selector).first
        if not btn:
            raise Exception(JobError.ERR_ELEMENT_NOT_FOUND.value)
        btn.wait_for(state="visible", timeout=timeout_ms)
        btn.click()

    def apply_to_seek_job(self, resume_url, cover_letter_url):
        # Automate SEEK Quick Apply form completion including resume upload and employer questions
        """Applies to a Quick Apply job by filling out the application form"""
        page = self.page
        human_delay()

        upload_resume(page, resume_url)
        human_delay()
        delete_resume(page)
        human_delay()
        upload_cover_letter(page, cover_letter_url)
        human_delay()

        page.get_by_test_id("continue-button").click()
        human_delay()

        # Check for employer questions step
        if "Answer employer questions" in page.content():
            faq = self.jobgen_service.job_apply_faq()

            human_delay()
            seek_form_fill(page, faq, self.jobgen_service, resume_url)
            human_delay()

            page.get_by_test_id("continue-button").click()
            human_delay()

        # Skip update seek profile
        page.get_by_test_id("continue-button").click()
        human_delay()

        if not submit_application(page):
            raise Exception(JobError.ERR_SUBMIT_FAILED.value)

    def delete_applied_jobs(self):
        # Remove job applications from SEEK's "My Activity" section to maintain clean application history
        self.page.goto("https://www.seek.com.au/my-activity/applied-jobs")
        while True:
            # locate data-automation="job-item-0" elements
            human_delay()
            loc = self.page.locator('[data-automation="job-item-0"]')
            if loc.count() == 0:
                print("No more jobs to delete.")
                break

            # find buttons in this locator
            human_delay()
            button_loc = loc.locator("button")
            if not button_loc.count():
                print("No buttons found to delete jobs.")
                break
            button_loc.first.click()

            # find the delete button
            human_delay()
            delete_button = self.page.locator("#menu-actions-delete-job-0")
            delete_button.first.click()

            # confirm deletion
            human_delay()
            confirm_delete = self.page.locator("#dialog-delete-button-0")
            if not confirm_delete.count():
                print("No confirmation button found.")
                break
            confirm_delete.first.click()
            print("Job deleted.")
