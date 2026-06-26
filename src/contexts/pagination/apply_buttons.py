import re
import time

from rich.console import Console

from contexts.pagination.textboxes import check_page_type
from models.openai_service import OpenAIService

from .buttons import click_and_wait, detect_buttons, print_buttons

openai_service = OpenAIService()
console = Console()

def llm_options_to_apply(buttons):
    """Use LLM to select the best apply button from the list of buttons."""
    
    prompt = (
        f"Base on the data given, select the label with the highest chance of being a apply button,\n\n"
        f"I prefer to manually apply, so if there are multiple apply buttons, "
        f"please select the one that is less likely to be a seek or linkedin apply.\n\n"
        f"return only the label and the short selector in the format of 'label: 'example', selector:'example'\n\n"
        f"You will be penalised from returning extra information.\n\n"
        f"Buttons: {buttons}\n\n"
    )
    result = openai_service.create_response(prompt)

    print(f"LLM response: {result}")

    pattern = r"(\w+):\s*'([^']*)'"
    matches = re.findall(pattern, result)

    return {key: value for key, value in matches}


def select_best_apply_button(buttons):
    """Select the best apply button based on the LLM analysis."""

    candidate_list = ("apply", "i'm interested", "apply now", "apply here", "proceed")
    apply_buttons = [b for b in buttons if any(k in b['label'].lower() for k in candidate_list)]

    if len(apply_buttons) == 1:
        return apply_buttons[0]
    
    # If multiple buttons, use LLM to select the best one
    best_apply = llm_options_to_apply(buttons)
    if isinstance(best_apply, dict) and "selector" in best_apply:
        selected_button = next((b for b in buttons if b['selector'] == best_apply['selector']), None)
        return selected_button
    
    return None


def move_to_apply(page):
    """Click on the apply button if it exists."""

    buttons = detect_buttons(page)
    print_buttons(buttons)
    if not buttons:
        console.print("[bold red]No buttons found on the page.[/bold red]")
        return 'no_buttons'
    best_apply = select_best_apply_button(buttons)
    print(f"Best apply button: {best_apply}")
    if not best_apply:
        console.print("[bold red]No suitable apply button found.[/bold red]")
        return False

    return click_and_wait(best_apply['locator'], page), True


def walk_to_form(page, max_steps: int = 10):
    """Keep clicking preferred buttons until a form, registration, or login page is detected"""

    for step in range(max_steps):
        # sleep for a sec
        time.sleep(5)
        console.rule(f"[cyan]Autoclick step {step + 1}/{max_steps}[/cyan]")

        type_of_page = check_page_type(page)
        if type_of_page in ("form", "registration", "login"):
            console.print(f"[bold green]{type_of_page} detected - stopping clicks.[/bold green]")
            return page
        # Try the same logic as move_to_apply first
        page, clicked = move_to_apply(page)
        if clicked:
            continue
        else:
            raise RuntimeError("No button found or clicked.")

    console.print(f"[red]Reached {max_steps} steps without finding a form.[/red]")

    return None