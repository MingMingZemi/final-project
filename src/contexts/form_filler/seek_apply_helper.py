from rich.console import Console

from contexts.form_filler.checkbox_radio_fillers import (
    fill_fieldtype_type,
    fill_grouped_checkbox_type,
)
from contexts.form_filler.dropdown_fillers import fill_select_type
from contexts.form_filler.file_upload_helpers import download_to_temp_file
from contexts.form_filler.text_fillers import fill_textarea_type
from contexts.form_filler.util_helper import get_label_text
from contexts.helper import human_delay

console = Console()


def seek_form_fill(page, faq, jobgen_service, resume_path):
    """Handles the filling of the Seek quick apply job application form."""

    form = page.locator("form").locator("div").nth(0)
    question_blocks = form.locator(":scope > *")
    count = question_blocks.count()

    # Loop through question blocks
    for i in range(count):
        block = question_blocks.nth(i)
        tag = block.evaluate("el => el.tagName.toLowerCase()")

        # Handle Fieldset type
        if tag == "fieldset":
            label = block.locator("legend").inner_text().strip()
            fill_fieldtype_type(block, label, faq)

        elif tag == "div":
            if block.locator("select").count() > 0:
                select = block.locator("select")
                question_text = get_label_text(block, select)
                fill_select_type(select, question_text, faq, resume_path)
            elif block.locator("input[type='checkbox']").count() > 0:
                question_text = block.locator("strong").inner_text().strip()
                fill_grouped_checkbox_type(block, question_text, faq)
            elif block.locator("textarea").count() > 0:
                text_area = block.locator("textarea")
                question_text = get_label_text(block, text_area)
                fill_textarea_type(text_area, question_text, faq, jobgen_service)

        human_delay()


def upload_resume(page, resume_url):
    """Uploads the resume file to the application form."""

    with download_to_temp_file(resume_url, "resume.pdf") as file_path:
        page.get_by_test_id("resume-method-upload").check()
        page.locator("#resume-fileFile").set_input_files(file_path)
        page.wait_for_selector("text=Upload a different resumé")


def delete_resume(page):
    """Deletes uploaded resumes from the application form."""

    page.get_by_test_id("resume-method-change").check()
    page.get_by_test_id("deleteButton").click()
    human_delay()
    page.get_by_test_id("delete-confirmation").click()
    page.get_by_test_id("resume-method-upload").check()


def upload_cover_letter(page, cover_url):
    """Uploads the cover letter file to the application form."""

    with download_to_temp_file(cover_url, "cover_letter.pdf") as file_path:
        page.get_by_test_id("coverLetter-method-upload").check()
        page.locator("#coverLetter-fileFile").set_input_files(file_path)
        page.wait_for_selector("text=Upload a different cover letter")


def submit_application(page):
    """Submits the job application form."""

    console.print("[blue]Submitting application![/blue]")
    with page.expect_navigation():
        page.get_by_test_id("review-submit-application").click()

    if "success" in page.url:
        console.print("\n[green]APPLICATION SUBMITTED SUCCESSFULLY![/green]")
        return True
    else:
        console.print("\n[red]Application submission failed.[/red]")
        return False
