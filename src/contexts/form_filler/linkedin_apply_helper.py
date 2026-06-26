import fitz
import requests
from rich.console import Console

from contexts.form_filler.checkbox_radio_fillers import (
    fill_fieldtype_type,
    fill_grouped_checkbox_type,
    fill_single_checkbox_type,
)
from contexts.form_filler.dropdown_fillers import fill_select_type
from contexts.form_filler.file_upload_helpers import upload_file
from contexts.form_filler.text_fillers import fill_textbox_type
from contexts.form_filler.util_helper import get_label_text

console = Console()


def linkedin_form_fill(page, block, cover_letter_url, resume_url, faq, jobgen_service):
    """A function to fill the LinkedIn easy apply job application form."""

    # Locate form fields
    inputs = block.locator("input, textarea, select, fieldset")
    job_company = page.locator("#jobs-apply-header").inner_text().strip()

    for i in range(inputs.count()):
        if i >= inputs.count():
            break

        # Get the input fields
        input_field = inputs.nth(i)
        input_tag = input_field.evaluate("el => el.tagName.toLowerCase()")
        field_type = input_field.get_attribute("type")
        is_inside_fieldset = input_field.evaluate(
            "el => el.parentElement?.closest('fieldset') !== null"
        )
        role = input_field.get_attribute("role")

        label_text = get_label_text(page, input_field)

        # Handle file uploads for resume and cover letter
        if field_type == "file" and label_text:
            if "resume" in label_text.lower():
                upload_file(input_field, resume_url, "resume.pdf")
            elif "cover letter" in label_text.lower():
                upload_file(input_field, cover_letter_url, "cover_letter.pdf")
            continue

        # Skip hidden fields
        if field_type == "hidden" or is_inside_fieldset or not input_field.is_visible():
            continue

        div_block = input_field.locator("xpath=ancestor::div[1]")

        # Handle select dropdowns
        if input_tag == "select":
            fill_select_type(input_field, label_text, faq, resume_url)
        # Handle fieldset types
        elif input_tag == "fieldset":
            if input_field.locator("input[type=radio]").count() > 0:
                if "tiktok" in job_company.lower():
                    label_span = input_field.locator("xpath=preceding::span[2]")
                    if label_span.count() > 0:
                        label_text = label_span.inner_text()
                        fill_fieldtype_type(div_block, label_text, faq)
                else:
                    fill_fieldtype_type(div_block, label_text, faq)
            # Handle checkbox groups
            elif input_field.locator("input[type=checkbox]"):
                if "tiktok" in job_company.lower():
                    label_span = input_field.locator("xpath=preceding::span[2]")
                    if label_span.count() > 0:
                        label_text = label_span.inner_text()
                else:
                    label_text = input_field.locator("legend").inner_text()
                fill_grouped_checkbox_type(input_field, label_text, faq)
        # Handle text areas
        elif input_tag == "textarea":
            if "cover letter" in label_text.lower():
                fill_textbox_coverletter(input_field, cover_letter_url)
            else:
                fill_textbox_type(input_field, label_text, faq, jobgen_service)
        elif input_tag == "input":
            # Handle combobox
            if role == "combobox":
                fill_linkedin_combobox_type(
                    page, input_field, label_text, faq, jobgen_service
                )
            # Handle checkbox
            elif field_type == "checkbox":
                fill_single_checkbox_type(input_field, label_text, faq)
            # Handle text input
            elif field_type == "text" or field_type == "email":
                ancestor_div = div_block.locator("xpath=ancestor::div[3]")
                try:
                    error_span = ancestor_div.locator(
                        'div[id^="single-line-text-form-component-formElement-"] >> span.artdeco-inline-feedback__message'
                    )
                    if error_span.count() > 0:
                        error_msg = error_span.inner_text().strip()
                        label_text += f" (An error occurred: {error_msg})"
                except Exception:
                    # If anything goes wrong, skip appending error
                    pass
                fill_textbox_type(input_field, label_text, faq, jobgen_service)


def fill_textbox_coverletter(field, cover_letter_url):
    """Fills the textbox with the cover letter content"""

    response = requests.get(cover_letter_url)
    file_path = "Cover_letter.pdf"

    # Save the downloaded content to a temporary file
    with open(file_path, "wb") as tmp_file:
        tmp_file.write(response.content)
        print("Downloaded to:", tmp_file.name)

    # Open the PDF and extract text
    with fitz.open(file_path) as doc:
        text = ""
        for page in doc:
            text += page.get_text()

    field.fill(text.strip())


def get_progress_value(page):
    """Gets the progress value from the progress element"""

    progress = page.query_selector("progress")
    if progress:
        value = progress.get_attribute("value")
        return float(value) if value else None
    return None


def check_progress_change(
    page, prev_progress, form, cover_letter_url, resume_url, faq, button, jobgen_service
):
    """Checks if the progress has changed and takes action accordingly"""

    new_progress = get_progress_value(page)
    if new_progress is not None and new_progress != prev_progress:
        console.print(
            f"[green]Progress changed: {prev_progress} → {new_progress}[/green]"
        )
    # If the progress has not changed, retry the form filling
    else:
        linkedin_form_fill(
            page, form, cover_letter_url, resume_url, faq, jobgen_service
        )
        button.click()


def fill_linkedin_combobox_type(page, input_field, question, faq, jobgen_service):
    """Fills the LinkedIn combobox type input field."""

    # Handle combobox
    print("Handling combobox...")
    # Semi-fill box
    fill_textbox_type(input_field, question, faq, jobgen_service)
    # Get listbox
    listbox_id = input_field.get_attribute("aria-owns")

    if not listbox_id:
        return

    # Get listbox element
    listbox = page.locator(f"#{listbox_id}")
    control = page.locator(f"[aria-controls='{listbox_id}']")

    # Click the control to open the listbox
    control.first.click()

    # Wait for the listbox to be visible
    listbox.wait_for(state="visible")
    # Get options in the listbox
    options = listbox.locator("[role=option]")

    # Click first option
    if options:
        options.first.click()
