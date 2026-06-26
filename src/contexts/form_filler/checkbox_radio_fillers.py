from rich.console import Console

from contexts.form_filler.util_helper import get_label_text, similar
from contexts.helper import human_delay
from models.openai_service import OpenAIService

console = Console()

# Initialize OpenAI API client with the prompt
openai = OpenAIService()
sys_prompt = "You are a form filling assistant for job applications. Answer the questions based on the FAQ data provided."


def fill_single_checkbox_type(field, question_text, faq):
    """Fills the Checkbox type field for pages."""

    # If there are hidden inputs for bots, skip.
    if "bot" in question_text:
        return

    # Create a prompt for the LLM using the FAQ.
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())
    prompt = f"""
    Answer with only "yes" or "no".
    Should this checkbox be checked?
    
    Question: {question_text}
    FAQ Data: {faq_str}
    """

    # Get the answer from the llm
    llm_answer = (
        openai.create_response(
            system_prompt=sys_prompt,
            user_prompt=prompt,
            temperature=0.7,
        )
        .lower()
        .strip()
    )
    print(f"LLM answered: {llm_answer}")

    # Determine if the checkbox should be checked
    should_check = "yes" in llm_answer
    if (
        should_check
        or "terms" in question_text.lower()
        or "conditions" in question_text.lower()
    ):
        field.check(force=True)
    else:
        field.uncheck(force=True)


def fill_radio_fieldset_type(page, fieldset, faq):
    """Fills the Radio Fieldset type field for pages."""

    # Get the complete HTML and the FAQ data to creat the prompt.
    fieldset_html = fieldset.evaluate("el => el.outerHTML")
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())
    prompt = (
        f"Take a look at the following HTML of a fieldset with a question and radio buttons for options.\n\n"
        f"I want you to select the option that bests answers the question using the faq data provided.\n\n"
        f"Once you have the answer, you must return me the specific radio to check.\n\n"
        f"Your response should not have any other text expect for the radio element to check.\n\n"
        f"Only respond with the input id of the element.\n\n"
        f"Fieldset HTML: {fieldset_html}\n\n"
        f"FAQ Data:\n{faq_str}\n"
    )

    answer = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.7,
    )

    print(f"Selected radio: {answer}")
    radio = page.locator(f"input#{answer}")
    radio.check()


def fill_standalone_radio_type(page, field, faq):
    """Fills the standalone radio type field for pages."""

    name = field.get_attribute("name")
    radios = page.locator(f'input[type="radio"][name="{name}"]')
    count = radios.count()
    console.print(f"[blue]Found {count} standalone radios for group '{name}'[/blue]")

    question = "Unknown question"

    options_html = []
    for i in range(count):
        r = radios.nth(i)
        rid = r.get_attribute("id")

        if rid:
            # Get the label if there is an id
            lbl = page.locator(f'label[for="{rid}"]')
            if lbl.count():
                text = lbl.first.inner_text().strip()
                html = lbl.first.evaluate("el => el.outerHTML")
            else:
                # If no label use aria-label
                text = (
                    r.get_attribute("aria-label")
                    or r.get_attribute("value")
                    or f"option {i}"
                )
                html = r.evaluate("el => el.outerHTML")
        else:
            text = (
                r.get_attribute("aria-label")
                or r.get_attribute("value")
                or f"option {i}"
            )
            html = r.evaluate("el => el.outerHTML")

        options_html.append(html)
        console.print(f"  {i}) {text}")

    # Build LLM prompt
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())
    prompt = (
        "Only pick one option number using the FAQ Data.\n"
        f"Once you have the answer, you must return me the specific radio to check.\n\n"
        f"Your response should not have any other text expect for the radio element to check.\n\n"
        f'Only respond with the input id of the element For example if the id is id="JobAdScreeningQuestion_1_1" only return "JobAdScreeningQuestion_1_1".\n\n'
        f"DO NOT provide the option number as a response only.\n\n"
        f"You will be penalised if you provide extra info other then the id.\n\n"
        f"FAQ Data:\n{faq_str}\n"
        f"Question: {question}\n\n"
        "Options HTML:\n"
        + "\n".join(f"{i}) {opt}" for i, opt in enumerate(options_html))
    )

    selected = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.5,
    )

    selected = selected.strip()
    console.print(f"[green]LLM answered:[/green] {selected}")

    # Try to find the radio by id
    locator = page.locator(f'input[type="radio"][id="{selected}"]')
    if locator.count() == 0:
        # if not try by name and value
        locator = page.locator(
            f'input[type="radio"][name="{name}"][value="{selected}"]'
        )

    # If radio still not found, fallback to first radio
    if locator.count() == 0:
        locator = radios.nth(0)

    locator.check(force=True)
    did_id = (
        locator.get_attribute("id") or locator.get_attribute("value") or "<unknown>"
    )
    console.print(f"[green]Checked radio ({did_id})[/green]")


def fill_fieldtype_type(block, label, faq):
    """Fills the fieldtype type for Seek & LinkedIn."""

    field = get_fieldset(block, label)

    options_str = "\n".join(
        f"{i}) {opt['label']}" for i, opt in enumerate(field["options"])
    )

    # Create a prompt for the LLM using the FAQ.
    prompt = f"""
    Answer with only the option number.
    Question: {field['question']}
    Options: {options_str}
    FAQ_data: {faq}
    """

    # Get the answer from the llm
    opt = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.7,
    ).strip()

    field["options"][int(opt)]["locator"].click(force=True)


def get_fieldset(fieldset, question):
    """Extracts the question and options from a fieldset element."""
    result = {}
    options = []

    inputs = fieldset.locator("input")
    for j in range(inputs.count()):
        inp = inputs.nth(j)
        label_text = inp.evaluate(
            """
            el => {
                const label = el.closest("label") || document.querySelector(`label[for="${el.id}"]`);
                return label ? label.innerText.trim() : "";
            }
            """
        )
        options.append({"label": label_text, "locator": inp})

    result["question"] = question
    result["options"] = options
    return result


def get_options(block, checkboxes):
    """Extracts the options from a block of checkboxes."""
    options = []
    for cb in checkboxes:
        label = get_label_text(block, cb)
        options.append(label)
    return options


def fill_grouped_checkbox_type(block, label, faq):
    """Fills the checkbox type for Seek & LinkedIn."""

    # Get all checkboxes and their labels
    checkboxes = block.locator('input[type="checkbox"]').all()
    options = get_options(block, checkboxes)
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())

    # Build the prompt for the LLM
    prompt = (
        f"Answer by selecting only the options separated by commas, using the FAQ Data\n\n"
        f"Question: {label}\n\n"
        f"Options: {options}\n\n"
        f"FAQ Data:\n{faq_str}\n"
    )

    # Get the answer from the llm
    llm_options = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.7,
    ).strip()

    matched_options = [
        opt.strip().lower() for opt in llm_options.split(",") if opt.strip()
    ]
    matched = []

    for cb in checkboxes:
        label = get_label_text(block, cb)
        if not label:
            continue

        for option in matched_options:
            if similar(option, label):
                matched.append(cb)
                break

    for cb in checkboxes:
        if cb in matched:
            if not cb.is_checked():
                cb.check(force=True)
                human_delay()
        else:
            if cb.is_checked():
                cb.uncheck(force=True)
                human_delay()
