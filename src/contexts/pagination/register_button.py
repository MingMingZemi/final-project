import re

from rich.console import Console

from contexts.pagination.buttons import click_and_wait, detect_buttons, print_buttons
from models.openai_service import OpenAIService

openai_service = OpenAIService()
console = Console()

def llm_options_to_register(buttons):
    """Use LLM to select the best register button from the list of buttons."""

    prompt = (
        f"Base on the data given, select the label with the highest chance of being a button that leads us to creating an account.\n\n"
        f"Amongst the most likely candidates, prioritise the locator from popup window.\n\n"
        f"Return only the label and the short selector in the format of 'label: 'example', selector:'example'\n\n"
        f"You will be penalised from returning extra information.\n\n"
        f"Buttons: {buttons}\n\n"
    )
    result = openai_service.create_response(prompt)
    print(f"LLM response: {result}")
    pattern = r"(\w+):\s*'([^']*)'"
    matches = re.findall(pattern, result)

    return {key: value for key, value in matches}


def select_best_register_button(buttons):
    """Select the best register button based on the LLM analysis."""

    candidate_list = ("register", "create")
    register_buttons = [b for b in buttons if any(k in b['label'].lower() for k in candidate_list)]

    if len(register_buttons) == 1:
        return register_buttons[0]
    
    # If multiple buttons, use LLM to select the best one
    best_register = llm_options_to_register(buttons)
    if isinstance(best_register, dict) and "selector" in best_register:
        selected_button = next((b for b in buttons if b['selector'] == best_register['selector']), None)
        return selected_button
    
    return None


def click_on_registration_button(page):
    """Click on the registration button if it exists."""

    buttons = detect_buttons(page)
    print_buttons(buttons)
    if not buttons:
        console.print("[bold red]No buttons found on the page.[/bold red]")
        return False
    
    best_registration = select_best_register_button(buttons)
    if not best_registration:
        console.print("[bold red]No suitable registration button found.[/bold red]")
        return False

    click_and_wait(best_registration['locator'], page)
    console.print(f"[bold green]Clicked on registration button: {best_registration['label']}[/bold green]")

    return True
