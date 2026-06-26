import os

from dotenv import load_dotenv
from rich.console import Console

from contexts.db_services import DB_services
from contexts.form_filler.checkbox_radio_fillers import (
    fill_radio_fieldset_type,
    fill_single_checkbox_type,
    fill_standalone_radio_type,
)
from contexts.form_filler.dropdown_fillers import (
    fill_combobox_type,
    fill_select_type,
    fill_widget_type,
)
from contexts.form_filler.file_upload_helpers import upload_file
from contexts.form_filler.text_fillers import (
    fill_email_password_type,
    fill_tel_type,
    fill_textarea_type,
    fill_textbox_type,
)
from contexts.form_filler.util_helper import get_label_text

console = Console()
load_dotenv()
db_service = DB_services()


def apply_to_external_job(
    email, resume_path, cover_letter_path, page, company, faq=None, jobgen_service=None
):
    """Fills out the form on external job sites."""

    # Locate all relevant input fields
    inputs = page.locator(
        "input:visible, textarea, select, fieldset, [aria-haspopup='listbox'], input[type='file']"
    )
    # Set default password from env for creating accounts
    password = db_service.get_job_account(email, company) or os.getenv("PASSWORD")

    # Get the types of input fields that needs to be filled
    count = inputs.count()
    for i in range(count):
        field = inputs.nth(i)

        if field.count() == 0:
            continue

        # Get the input type
        input_type = field.get_attribute("type")
        if input_type != "file" and (input_type == "hidden" or not field.is_visible()):
            continue

        # Get the tag name and role
        tag = field.evaluate("el => el.tagName.toLowerCase()")
        role = field.get_attribute("role")
        has_popup = field.get_attribute("aria-haspopup")

        # Get the label text (question) and individual fields
        label_text = get_label_text(page, field) or "[No label]"
        if "setting" in label_text.lower() or "english" in label_text.lower():
            continue
        console.print(
            f"[bold]Detected Field:[/bold] {label_text} ({tag}, {input_type})"
        )

        # Get the parent div
        div_block = field.locator("xpath=ancestor::div[1]")

        # File Inputs (Resume/CV or Cover Letter)
        if input_type == "file":
            if "cover" in label_text.lower():
                upload_file(field, cover_letter_path, "Cover_Letter.pdf")
            else:
                upload_file(field, resume_path, "Resume.pdf")
        # Text Area Inputs
        elif tag == "textarea":
            fill_textarea_type(field, label_text, faq, jobgen_service)
        # ComboBox Inputs
        elif role == "combobox" or has_popup == "listbox":
            fill_combobox_type(page, field, label_text, faq)
        # Button Inputs
        elif input_type == "button":
            continue
        # Email input
        elif input_type == "email" or "email" in label_text.lower().strip():
            fill_email_password_type(field, email)
        # Password input
        elif input_type == "password" or "password" in label_text.lower().strip():
            fill_email_password_type(field, password)
        # Select Inputs
        elif tag == "select":
            fill_select_type(field, label_text, faq, resume_path)
        # Text Inputs
        elif input_type == "text" or input_type == "email":
            fill_textbox_type(field, label_text, faq, jobgen_service)
        # Fieldset types / Radio Inputs
        elif tag == "fieldset" and field.locator("input[type='radio']").count() > 0:
            fill_radio_fieldset_type(page, field, faq)
        # Standalone Radio inputs (not in fieldset)
        elif input_type == "radio":
            if field.locator("xpath=ancestor::fieldset").count() > 0:
                continue
            fill_standalone_radio_type(page, field, faq)
        # Checkbox Inputs
        elif input_type == "checkbox":
            fill_single_checkbox_type(field, label_text, faq)
        # Telephone inputs
        elif input_type == "tel":
            fill_tel_type(field, label_text, faq)
        # Widget type inputs (myworkday edge case)
        elif div_block.locator("input[data-uxi-widget-type]").count() > 0:
            fill_widget_type(page, field, label_text, faq)
