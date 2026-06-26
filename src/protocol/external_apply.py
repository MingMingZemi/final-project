from __future__ import annotations

import os

from dotenv import load_dotenv
from rich.console import Console

from contexts.db_services import DB_services
from contexts.form_filler.form_filler_external import apply_to_external_job
from contexts.pagination.apply_buttons import walk_to_form
from contexts.pagination.continue_buttons import continue_to_apply
from contexts.pagination.login_button import click_on_login_button
from contexts.pagination.register_button import click_on_registration_button
from contexts.pagination.textboxes import check_page_type
from models.job_models import JobError

console = Console()
load_dotenv()
db_service = DB_services()

def apply_external(company, email, resume_url, cover_url, page, faq=None, jobgen_service=None):
    # external job application process by handling different page types and user account states
    modal = False
    while True:
        has_account = db_service.check_job_account_exists(email, company)
        console.print(f"Has job account: {has_account}")

        correct_page = "registration" if not has_account else "login"
        type_of_page = check_page_type(page)
        console.print(f"Type of page: {type_of_page}")
        match type_of_page:
            case "registration" | "login":
                # Handle user authentication pages by switching between login and registration forms
                # Check if current page type matches what we need based on account existence
                if type_of_page != correct_page:
                    # User has account but page shows registration form - switch to login
                    if correct_page == "login":
                        console.print(
                            "[bold red]You already have an account. Switching to login form.[/bold red]"
                        )
                        modal = click_on_login_button(page)
                    # User doesn't have account but page shows login form - switch to registration
                    else:
                        console.print(
                            "[bold red]You don't have an account. Switching to registration form.[/bold red]"
                        )
                        click_on_registration_button(page)
                
                # Fill out the authentication form using appropriate page context
                if modal:
                    # Use modal dialog for form filling if login opened a popup
                    apply_to_external_job(
                        email, resume_url, cover_url, modal, company, faq=faq, jobgen_service=jobgen_service
                    )
                else:
                    # Use main page for form filling if no modal was opened
                    apply_to_external_job(
                        email, resume_url, cover_url, page, company, faq=faq, jobgen_service=jobgen_service
                    )
                
                # Save new account credentials to database after successful registration
                if correct_page == "registration":
                    db_service.add_new_job_account(
                        email, os.getenv("PASSWORD"), company
                    )
                    console.print("Created an account!")

                # Attempt to proceed to the next step (application form or job posting)
                status = continue_to_apply(page, correct_page, modal)

            case "further":
                # Navigate through intermediate pages to reach the actual application form
                try:
                    page = walk_to_form(page, max_steps=10)
                    console.print(
                        "[bold green]Reached the application page![/bold green]"
                    )
                except RuntimeError as e:
                    console.print(
                        f"[bold red]Error during form navigation: {e}[/bold red]"
                    )
                    raise Exception(JobError.ERR_ELEMENT_NOT_FOUND.value)

            case "form":
                # Fill and submit the job application form with retry logic for potential captcha handling
                status = ""
                count = 0
                while status != "submitted":
                    apply_to_external_job(
                        email, resume_url, cover_url, page, company, faq=faq, jobgen_service=jobgen_service
                    )
                    status = continue_to_apply(page, type_of_page)
                    count += 1
                    if count > 15:
                        console.print(
                            "[bold red]Too many attempts to submit the form. High chance of a captcha.[/bold red]"
                        )
                        raise Exception(JobError.ERR_FORM_BLOCKED.value)
                console.print("[bold green]Form submitted successfully![/bold green]")
                break
