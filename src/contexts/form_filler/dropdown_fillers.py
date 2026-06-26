from rich.console import Console

from contexts.form_filler.util_helper import download_to_text
from contexts.helper import human_delay
from models.openai_service import OpenAIService

console = Console()

# Initialize OpenAI API client with the prompt
openai = OpenAIService()
sys_prompt = "You are a form filling assistant for job applications. Answer the questions based on the FAQ data provided."


def fill_combobox_type(page, field, question_text, faq):
    """Fills the Combobox type field for pages."""

    field.click()
    human_delay()

    # Get listbox
    listbox_id = field.get_attribute("aria-owns") or field.get_attribute(
        "aria-controls"
    )
    if not listbox_id:
        return
    listbox = page.locator(f"[id='{listbox_id}']").first

    # Get options in the listbox
    options = listbox.locator("[role='option']")

    option_texts = [options.nth(j).inner_text().strip() for j in range(options.count())]

    # Create a prompt for the LLM using the FAQ.
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())
    prompt = (
        "Answer with only the option number.\n\n"
        f"Question: {question_text}\n\n"
        f"Options:\n"
        + "\n".join(f"{i}) {t}" for i, t in enumerate(option_texts))
        + f"\nFAQ Data:\n{faq_str}\n\n"
        + "return the index of the option to select.\n\n"
        + "you will be penalised for returning anything other than a index number.\n\n"
    )

    # Get the answer from the llm
    llm_answer = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.2,
    )
    print(f"LLM answered: {llm_answer}")

    # Click on the option index for the answer
    idx = int(llm_answer.strip())
    if 0 <= idx < len(option_texts):
        options.nth(idx).click()
        human_delay(2, 3)


def fill_widget_type(page, field, label_text, faq):
    """Fills the widget type fields for Seek & LinkedIn."""

    field.click(force=True)
    human_delay()

    # Get listbox
    listbox_id = field.get_attribute("data-uxi-multiselect-id")
    if not listbox_id:
        return
    widget = page.locator(f"[data-associated-widget='{listbox_id}']").first
    options = widget.locator("[role='option']")

    # If there are no options or only a "no" option, add skills
    if options.count() == 0 or (
        options.count() == 1 and "no" in options.first.inner_text().strip().lower()
    ):
        # add skills
        mwd_fill_uxi_select(page, field, faq)
        return

    option_texts = [options.nth(j).inner_text().strip() for j in range(options.count())]

    # Create a prompt for the LLM using the FAQ.
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())
    prompt = (
        "Answer with only the option number.\n\n"
        f"Question: {label_text}\n\n"
        "Options:\n"
        "If none of the options match, return a random option number from the list of options.\n\n"
        + "\n".join(f"{i}) {t}" for i, t in enumerate(option_texts))
        + f"\nFAQ Data:\n{faq_str}"
    )
    # Get the answer from the llm
    llm_answer = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.3,
    )

    # Click on the option index for the answer
    idx = int(llm_answer.strip())
    if 0 <= idx < len(option_texts):
        currnet_option = options.nth(idx)
        # Check if the current option is a widget type
        if (
            currnet_option.locator("div[data-uxi-widget-type]").count() > 0
            and currnet_option.locator('input[type="radio"]').count() == 0
        ):
            option_to_click = currnet_option.locator("div[data-uxi-widget-type]")
            fill_widget_type(page, option_to_click, label_text, faq)
            human_delay(2, 3)
        else:
            options.nth(idx).click()
            human_delay(2, 3)


def fill_select_type(field, question_text, faq, cv_path=None):
    """Fills the Select type field for pages."""

    # Get the options in the select field
    options = field.locator("option")
    option_count = options.count()
    option_texts = [options.nth(i).inner_text().strip() for i in range(option_count)]

    valid_options = [
        (i, text)
        for i, text in enumerate(option_texts)
        if text and "choose" not in text.lower()
    ]

    # Create a prompt for the LLM using the FAQ and make it choose a select option.
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())
    # Add the cv into the prompt
    cv_str = download_to_text(cv_path)

    prompt = (
        "Answer with only the option number using the FAQ Data and Cover Letter Data.\n\n"
        f"You cannot answer with the default option or you will be penalised.\n\n"
        f'For example if the first option is "Select" or "Choose an option", you must select a different option.\n\n'
        f"Question: {question_text}\n\n"
        "Options:\n"
        + "\n".join(f"{i}) {t}" for i, t in valid_options)
        + f"\n\nFAQ Data:\n{faq_str}"
        + f"\n\nCover Letter Data:\n{cv_str}"
    )

    # Get the answer from the llm
    llm_answer = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.3,
    )

    print(f"LLM answered: {llm_answer}")

    # Get the index of the selected option
    idx = int(llm_answer.strip())
    if any(i == idx for i, _ in valid_options):
        value = options.nth(idx).get_attribute("value")
        field.select_option(value=value)


def mwd_fill_uxi_select(page, field, faq):
    """Fills the UXI select field with options from the FAQ."""
    skills = [
        value
        for key, value in faq.items()
        if key.startswith("skill") and not key.endswith("years_of_experience")
    ]

    for skill in skills:
        field.click()
        field.fill(skill.strip().lower())
        field.press("Enter")

        id = field.get_attribute("data-uxi-multiselect-id")

        # find list widget
        widget = page.locator(f"[data-associated-widget='{id}']").first

        opt = widget.locator("[role='option']").first

        # if opt.get_attribute("data-automation-checked") == "false":
        opt.click()

    # Click 50px to the right of the input
    page.mouse.click(0, 0, delay=100)
