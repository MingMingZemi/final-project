import re

from rich.console import Console

from models.openai_service import OpenAIService

from .buttons import click_and_wait, detect_buttons, detect_modal

openai_service = OpenAIService()
console = Console()

def llm_options_to_continues(buttons, status):
    """Use LLM to select the best continue button from the list of buttons based on the status."""

    prompt = (
        f"Base on the data given, select the label with the highest chance of being a button that {status},\n\n"
        f"Return only the label and the short selector in the format of 'label: 'example', selector:'example'\n\n"
        f"You will be penalised from returning extra information.\n\n"
        f"Buttons: {buttons}\n\n"
    )
    result = openai_service.create_response(prompt)
    print(f"LLM response: {result}")

    pattern = r"(\w+):\s*'([^']*)'"
    matches = re.findall(pattern, result)

    return {key: value for key, value in matches}


def llm_options_to_verify_submit(button):
    """Use LLM to verify if the button is a submit button."""
    prompt = (
        f"Base on the data given, verify if the given label is a button that submits and terminates the application process,\n\n"
        f"Return only one word yes or no, \n\n"
        f"You will be penalised from returning extra information.\n\n"
        f"Button: {button}\n\n"
    )
    result = openai_service.create_response(prompt)

    return 'submitted' if result.strip().lower() == 'yes' else 'continue_clicked'


def select_best_continue_button(buttons, status):
    """Select the best continue button based on the status."""

    candidate_list = ("continue", "next", "submit", "proceed")
    continue_buttons = [b for b in buttons if any(k in b['label'].lower() for k in candidate_list)]
    if len(continue_buttons) == 1:
        return continue_buttons[0]
    
    # If multiple buttons, use LLM to select the best one
    best_continue = llm_options_to_continues(buttons, status)
    if isinstance(best_continue, dict) and "selector" in best_continue:
        selected_button = next((b for b in buttons if b['selector'] == best_continue['selector']), None)
        return selected_button
    
    return None


def continue_to_apply(page, status, modal=False):
    """Click on the continue button based on the status and modal state."""

    if not modal:
        console.print("[bold green]No modal detected. Continuing with page root for button detection.[/bold green]")
        buttons = detect_buttons(page)
    else:
        console.print("[bold red]Modal detected. Switching to modal root for button detection.[/bold red]")
        modal_root = detect_modal(page)
        buttons = detect_buttons(modal_root)

    if not buttons:
        console.print("[bold red]No buttons found on the page.[/bold red]")
        return 'no_buttons'

    best_continue = select_best_continue_button(buttons, status)
    if not best_continue:
        console.print("[bold red]No suitable continue button found.[/bold red]")
        return 'no_continue_clicked'
    
    click_and_wait(best_continue['locator'], page)
    if 'submit' in best_continue['label'].lower():
        return 'submitted'
    console.print(f"[bold green]Clicked on continue button: {best_continue['label']}[/bold green]")

    return llm_options_to_verify_submit(best_continue)
