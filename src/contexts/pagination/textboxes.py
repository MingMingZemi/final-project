from rich.console import Console
from rich.table import Table

from models.openai_service import OpenAIService

openai_service = OpenAIService()
console = Console()

def detect_textboxes(page):
    """Detect textboxes on the page and return their labels and selectors."""

    # select common text-entry controls: text inputs (explicit or default) and textareas
    sel = (
        "input[type='text']:visible, input[type='email']:visible, input[type='password']:visible,"
        "input:not([type]), textarea"
    )
    els = page.locator(sel)
    textboxes = []
    count = els.count()

    for i in range(count):
        el = els.nth(i)
        # try to get the label from the closest <label> element
        label = el.evaluate("""
            e => {
                const wrapper = e.closest('label');
                return wrapper ? wrapper.innerText.trim() : '';
            }
        """)
        # try <label for="...">
        if not label:
            el_id = el.get_attribute("id")
            if el_id:
                lbl = page.locator(f"label[for='{el_id}']")
                if lbl.count():
                    label = lbl.first.inner_text().strip()

        # try aria-labelledby
        if not label:
            labelled = el.get_attribute("aria-labelledby")
            if labelled:
                parts = []
                for ref in labelled.split():
                    node = page.locator(f"#{ref}")
                    if node.count():
                        parts.append(node.first.inner_text().strip())
                label = " ".join(parts)

        # try aria-label or placeholder
        if not label:
            label = (
                el.get_attribute("placeholder") or
                el.get_attribute("aria-label") or
                ""
            ).strip()

        # try value or name
        if not label:
            label = el.evaluate("""
                e => {
                    let sib = e.previousElementSibling;
                    while (sib) {
                        if (sib.tagName.toLowerCase() === 'label') {
                            return sib.innerText.trim();
                        }
                        sib = sib.previousElementSibling;
                    }
                    return '';
                }
            """)
        
        if not label:
            continue

        tag = el.evaluate("el => el.tagName.toLowerCase()")
        id_attr = el.get_attribute("id") or ""
        class_attr = " ".join((el.get_attribute("class") or "").split()[:3])
        short_sel = f"{tag}{'#'+id_attr if id_attr else ''}"
        if class_attr:
            short_sel += "." + ".".join(class_attr.split())

        textboxes.append({
            "label": label,
            "selector": short_sel
        })

    return textboxes


def print_textboxes(textboxes, where=""):
    """Print detected textboxes in a formatted table."""

    t = Table(title=f"Textboxes {where}", expand=True, show_lines=False)
    t.add_column("Visible label", style="white")
    t.add_column("Short selector", style="green")
    for tb in textboxes:
        t.add_row(tb["label"], tb["selector"])
    console.print(t)


def llm_options_to_textboxes(textboxes):
    """Use OpenAI's LLM to determine if the page is a registration or login form based on textboxes."""

    prompt = (
        "Based on the data given, determine if this page is an account registration or a log in page.\n\n"
        "Respond with one word: registration or login.\n\n"
        f"Textboxes: {textboxes}\n"
    )
    response = openai_service.create_response(prompt)

    return response.strip().lower()


def check_page_type(page):
    # Analyze detected textboxes to classify page type as login, registration, form, or navigation page
    has_name = False
    has_email = False
    has_password = False
    textboxes = detect_textboxes(page)
    print_textboxes(textboxes, "on job page")
    console.print(f"[green]{len(textboxes)}[/green] text-entry elements detected.\n")
    for textbox in textboxes:
        if 'name' in textbox["label"].lower():
            has_name = True  # quick check for common form fields
            print(f"Found name field: {textbox['label']}")
        if 'email' in textbox["label"].lower():
            has_email = True
            print(f"Found email field: {textbox['label']}")
        if 'password' in textbox["label"].lower():
            has_password = True
            print(f"Found password field: {textbox['label']}")

    print(f"has_name: {has_name}, has_email: {has_email}, has_password: {has_password}")
    # If a password field is present, use LLM to determine page type
    if has_password:
            return llm_options_to_textboxes(textboxes)
    # If a name or email field is present, classify as a form
    # Else classify as a navigation page
    if has_name or has_email:
        return 'form'
    else:
        return 'further'
        
