import time

from playwright.sync_api import BrowserContext, TimeoutError
from rich.console import Console

from contexts.db_services import DB_services
from contexts.form_filler.linkedin_apply_helper import (
    check_progress_change,
    get_progress_value,
    linkedin_form_fill,
)
from contexts.helper import human_delay
from contexts.jobgen_service import JobGenService
from contexts.matcher import Matcher
from contexts.scrape_and_apply_helper import print_job_info, safe_get_text
from contexts.token_manager import TokenManager
from models.job_models import JobError, JobPreferences
from protocol.external_apply import apply_external

console = Console()


class Linkedin:
    BASE_URL = "https://www.linkedin.com"

    def __init__(
        self,
        ctx: BrowserContext,
        job_preferences: JobPreferences,
        token_manager: TokenManager,
    ):
        # Initialize LinkedIn scraper with browser context and user preferences
        self.ctx = ctx
        self.page = ctx.new_page()
        self.db_service = DB_services()
        self.job_preferences = job_preferences
        self.jobgen_service = JobGenService(token_manager)
        self.matcher = Matcher()
        self.email = token_manager.get_email()
        self.job_count = 0

    def scrape_and_apply(self):
        # Main function that coordinates job searching, scraping, and application process
        """Run the LinkedIn job scraper."""
        console.print("Launching browser and searching for jobs in LinkedIn")

        self.search_linkedin_jobs()

        try:
            total_job_count = 0
            page_number = 1
            while True:
                console.print(f"\nProcessing page {page_number}")
                total_job_count += self.scroll_and_load_jobs()
                self.process_jobs(total_job_count)
                if not self.page:
                    break
                if not self.handle_linkedin_pagination(page_number):
                    console.print("No more pages to process.")
                    break
                
                page_number += 1
                self.page.wait_for_timeout(2000)
        except Exception as e:
            console.print(f"Scraping error: {e}")
        finally:
            self.ctx.close()

    def search_linkedin_jobs(self):
        # Navigate to LinkedIn job search page with user's specified criteria
        """Search for jobs on LinkedIn based on position and location."""
        jp = self.job_preferences

        seconds = int(jp.date_posted * 86400)
        search_url = f"{Linkedin.BASE_URL}/jobs/search/?keywords={jp.job_position}&location={jp.job_location}&f_TPR=r{seconds}&sortBy=DD"
        self.page.goto(search_url, timeout=60_000, wait_until="domcontentloaded")
        self.page.locator("div").first.wait_for(state="attached", timeout=15_000)

    def scroll_and_load_jobs(self):
        # Automatically scroll through job list to load all available jobs
        """Scroll through the job list to load all jobs."""

        pane = self.page.locator("div[data-results-list-top-scroll-sentinel] + ul")
        scroll_box = pane.locator("xpath=ancestor::div[1]")

        ticks = 0
        while ticks < 10:
            ticks += 1
            pos, height, view = scroll_box.evaluate(
                """el => [el.scrollTop, el.scrollHeight, el.clientHeight]"""
            )

            if pos + view >= height:
                break

            scroll_box.evaluate(f"el => el.scrollTop += {400}")
            human_delay()
        sum_jobs = pane.locator("li[data-occludable-job-id]").count()

        return sum_jobs if sum_jobs > 0 else 0

    def process_jobs(self, total_jobs):
        # Iterate through job listings, extract data, and attempt to apply to matching positions
        """Scrape job listings and apply to them."""

        # Find all job cards currently loaded on the page
        job_cards = self.page.locator("li[data-occludable-job-id]").all()

        # Early exit if no jobs found on current page
        if not job_cards:
            return self.job_count, True, []
        
        # Initialize counters for application statistics tracking
        skipped, easy, external = 0, 0, 0
        job_list_url = self.page.url
        
        # Extract job URLs from all cards before processing to avoid stale element issues
        jobs = []
        for job_card in job_cards:
            job_url_id, job_url = self.get_job_url_from_card(job_card)
            if not job_url_id or not job_url:
                continue
            jobs.append((job_url_id, job_url))

        # Process each job individually by navigating to its detailed page
        for job_url_id, job_url in jobs:
            self.job_count += 1
            # Navigate to individual job page for detailed information
            self.page.goto(job_url, timeout=30_000, wait_until="domcontentloaded")

            # Extract job details and determine application method (Easy Apply vs External)
            job_info, has_easy_apply, apply_button = self.scrape_linkedin_job_data(
                job_url_id
            )

            # Skip jobs with no data or jobs already applied to (duplicate prevention)
            if not job_info or self.db_service.check_job_applied(
                job_info.get("description")
            ):
                skipped += 1
                continue

            # Generate tailored resume and cover letter using AI service
            job_id, resume_url, cover_url = self.jobgen_service.get_job_apply_data(
                job_info
            )

            # Validate job-resume compatibility using matcher service
            if not self.matcher.job_matching(resume_url, job_info.get("description")):
                console.print(
                    f"[red]Job {self.job_count}/{total_jobs} does not match resume - skipping[/red]"
                )
                self.jobgen_service.job_apply_outcome(job_id, "Failed", "LinkedIn", JobError.ERR_MISSING_DATA.value)
                skipped += 1
                continue

            # If the job matches, click the apply button
            self.click_apply_button(apply_button, has_easy_apply)
            
            # Initialize success flag (Note: this appears to be unused in current logic)
            success = False
            try:
                # Get FAQ responses for potential employer questions
                faq = self.jobgen_service.job_apply_faq()
                
                # Route to appropriate application method based on job type
                if has_easy_apply:
                    easy += 1
                    # Use LinkedIn's native Easy Apply system
                    self.apply_to_linkedin_job(resume_url, cover_url, faq)
                else:
                    external += 1
                    # Use external application handler for company websites
                    apply_external(
                        job_info.get("company"),
                        self.email,
                        resume_url,
                        cover_url,
                        self.page,
                        faq=faq,
                    )
            except Exception as e:
                # Handle application errors with proper logging and error classification
                print(f"Error applying to job: {e}")
                errors = [er.value for er in JobError]
                # Normalize unknown errors to standard error code
                if e not in errors:
                    e = JobError.ERR_UNKNOWN.value
                console.print(f"Error: {e}")

                console.print(f"[red]❌ Failed to apply to job {self.job_count}[/red]")
                # Log application failure to tracking system
                self.jobgen_service.job_apply_outcome(job_id, "Failed", "LinkedIn", e)
                skipped += 1
                continue

            # Store successful application in database (Note: success flag logic issue)
            if success:
                self.db_service.store_job_info(
                    email=self.email,
                    link=job_info.get("link"),
                    job_title=job_info.get("title"),
                    company=job_info.get("company"),
                    location=job_info.get("location"),
                    description=job_info.get("description"),
                    salary=job_info.get("salary"),
                )
                # Log successful application outcome
                self.jobgen_service.job_apply_outcome(job_id, "Applied", "LinkedIn", "")

        # Display comprehensive application statistics summary
        console.print("\n[bold green]Summary:[/bold green]")
        console.print(f"Easy Apply: {easy}")
        console.print(f"External Apply: {external}")
        console.print(f"Skipped: {skipped}")
        
        # Return to job listing page for potential pagination
        self.page.goto(job_list_url, timeout=30_000, wait_until="domcontentloaded")

    def get_job_url_from_card(self, card):
        # Parse job card element to extract job ID and full URL for detailed view
        """Extract job ID and URL from a LinkedIn job card."""

        try:
            job_url_id = card.locator("div[data-job-id]").first.get_attribute(
                "data-job-id"
            )
            href = card.locator('a[href*="/jobs/view/"]').first.get_attribute("href")
            if href and href.startswith("/"):
                href = Linkedin.BASE_URL + href
            return job_url_id, href
        except Exception:
            return None, None

    def scrape_linkedin_job_data(self, job_url_id: str):
        # Extract complete job information and determine if application is possible
        """Scrape job data from a LinkedIn job page."""

        try:
            apply_button, is_easy_apply = self.get_apply_button()
            job_info = self.get_job_info(job_url_id)
            job_info["easy_apply"] = is_easy_apply
            print_job_info(job_info)
            
            return job_info, is_easy_apply, apply_button
        except Exception:
            console.print("Failed to scrape job")
            return None, False, None

    def get_apply_button(self):
        # Detect and classify apply button type (Easy Apply vs External Apply)
        """Check if the job has an easy apply option."""
        try:
            btn = self.page.locator("button#jobs-apply-button-id:visible").first
            if not btn:
                return None
            btn_text = btn.text_content() or ""
            aria_label = btn.get_attribute("aria-label") or ""
            data_job_id = btn.get_attribute("data-job-id")
            return btn, (
                "easy apply" in btn_text.lower()
                or "easy apply" in aria_label.lower()
                or data_job_id is not None
            )

        except Exception:
            return None

    def get_job_info(self, job_url_id: str):
        # Scrape job details including title, company, location, and description
        """Extract job metadata from the LinkedIn job page."""

        title = safe_get_text(
            self.page, "div.job-details-jobs-unified-top-card__job-title h1"
        )
        company = safe_get_text(
            self.page, "div.job-details-jobs-unified-top-card__company-name a"
        )
        location = safe_get_text(
            self.page,
            "div.job-details-jobs-unified-top-card__tertiary-description-container span.tvm__text--low-emphasis",
        )
        self.page.wait_for_timeout(3000)
        description = safe_get_text(self.page, "#job-details")

        return {
            "link": self.page.url,
            "job_url_id": job_url_id,
            "title": title,
            "company": company,
            "location": location,
            "platform": "LinkedIn",
            "salary": "Unknown",
            "description": description,
        }

    def click_apply_button(self, apply_button, has_easy_apply):
        # Handle clicking apply button and manage page transitions for different application types
        """Click the apply button and return the page."""
        if not apply_button:
            console.print("[red]No apply button found[/red]")
            return None

        try:
            if has_easy_apply:
                console.print("[green]Easy Apply found, clicking...[/green]")
                apply_button.click()
                self.page.wait_for_timeout(5000)
                return True
            else:
                console.print(
                    "[green]External Apply found, openning popup page...[/green]"
                )
                with self.page.expect_popup(timeout=10_000) as pop_ctx:
                    apply_button.click()
                self.page = pop_ctx.value
                return True

        except TimeoutError:
            console.print("[red]Timeout while clicking apply button[/red]")
            return False

    def apply_to_linkedin_job(self, resume_url, cover_letter_url, faq):
        # Automate LinkedIn Easy Apply form completion and submission process
        page = self.page
        console.print("[blue]Applying to easy apply job...[/blue]")

        # Main application loop - LinkedIn Easy Apply can have multiple steps/pages
        while True:
            # Locate the current form and fill it with user data
            form = page.locator("form")
            linkedin_form_fill(page, form, cover_letter_url, resume_url, faq, jobgen_service=self.jobgen_service)
            
            # Track progress to detect if we're stuck on the same step
            prev_progress = get_progress_value(page)
            
            # Check for different types of action buttons available
            button = page.query_selector('button[aria-label="Submit application"]')
            next_button = page.query_selector(
                'button[aria-label="Continue to next step"]'
            )
            
            # Case 1: Submit button is available - attempt final submission
            if button:
                button.click()
                # Check for success confirmation message
                success_element = page.locator(
                    "h3.jpac-modal-header", has_text="Your application was sent"
                )
                if success_element.count() > 0:
                    console.print("[blue]Submitting application...[/blue]")
                    return
                else:
                    # First submission failed - try filling form again and resubmit
                    linkedin_form_fill(page, form, cover_letter_url, resume_url, faq, jobgen_service=self.jobgen_service)
                    button.click()
                    success_element = page.locator(
                        "h3.jpac-modal-header", has_text="Your application was sent"
                    )
                    if success_element.count() > 0:
                        console.print("[blue]Submitting application...[/blue]")
                        return
                    else:
                        # Both submission attempts failed - raise error
                        console.print("[red]Application cannot be sent...[/red]")
                        raise Exception(JobError.ERR_SUBMIT_FAILED.value)
            
            # Case 2: Continue button is available - proceed to next step in multi-step process
            elif next_button:
                console.print("[blue]Continuing to next step...[/blue]")
                next_button.click()
                # Verify that progress actually changed after clicking
                check_progress_change(
                    page,
                    prev_progress,
                    form,
                    cover_letter_url,
                    resume_url,
                    faq,
                    next_button,
                    jobgen_service=self.jobgen_service,
                )
            
            # Case 3: Neither submit nor continue - look for review button (final step before submission)
            else:
                review_button = page.query_selector(
                    'button[aria-label="Review your application"]'
                )
                review_button.click()
                # Verify progress change during review step
                check_progress_change(
                    page,
                    prev_progress,
                    form,
                    cover_letter_url,
                    resume_url,
                    faq,
                    review_button,
                    jobgen_service=self.jobgen_service
                )
                human_delay()
                # After review, submit button should become available
                button = page.query_selector('button[aria-label="Submit application"]')
                if button:
                    console.print("[blue]Submitting application...[/blue]")
                    button.click()
                    return

    def handle_linkedin_pagination(self, page_number):
        # Manage LinkedIn search result pagination to access all available job listings
        """Handle pagination for LinkedIn job search results."""
        try:
            time.sleep(2)
            next_button = self.page.get_by_role(
                "button", name=f"Page {page_number + 1}"
            ).first
            if next_button.count() > 0:
                next_button.click()
                return True
            return False
        except Exception as e:
            console.print(f"Pagination failed: {str(e)[:50]}")
        return False
