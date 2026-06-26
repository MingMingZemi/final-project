import re

from rich.console import Console

from models.openai_service import OpenAIService

from .buttons import click_and_wait_for_modal, detect_buttons, print_buttons

openai_service = OpenAIService()
console = Console()

def llm_options_to_login(buttons):
    """Use LLM to select the best login button from the list of buttons."""

    prompt = (
        f"Base on the data given, select the label with the highest chance of being a button that leads us to signing in.\n\n"
        f"Amongst the most likely candidates, prioritise the locator from popup window.\n\n"
        f"If there are multiple buttons with the exact same label, return the first one."
        f"Return only the label and the short selector in the format of 'label: 'example', selector:'example'\n\n"
        f"You will be penalised from returning extra information.\n\n"
        f"Buttons: {buttons}\n\n"
    )
    result = openai_service.create_response(prompt)
    print(f"LLM response: {result}")
    pattern = r"(\w+):\s*'([^']*)'"
    matches = re.findall(pattern, result)
    return {key: value for key, value in matches}


def select_best_login_button(buttons):
    """Select the best login button based on the LLM analysis."""

    candidate_list = ("sign", "log")
    login_buttons = [b for b in buttons if any(k in b['label'].lower() for k in candidate_list)]
    
    if len(login_buttons) == 1:
        return login_buttons[0]
    
    # If multiple buttons, use LLM to select the best one
    best_login = llm_options_to_login(buttons)
    if isinstance(best_login, dict) and "selector" in best_login:
        selected_button = next((b for b in login_buttons if b['selector'] == best_login['selector']), None)
        return selected_button
    
    return None


def click_on_login_button(page):
    """Click on the login button if it exists."""

    buttons = detect_buttons(page)
    print_buttons(buttons)

    best_login = select_best_login_button(buttons)
    if not best_login:
        console.print("[bold red]No suitable login button found.[/bold red]")
        return False
    
    modal = click_and_wait_for_modal(best_login['locator'], page)
    return modal if modal else None
