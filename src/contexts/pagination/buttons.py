import time

from playwright.sync_api import TimeoutError
from rich.console import Console
from rich.table import Table

console = Console()

def print_buttons(buttons):
    """Print detected buttons in a formatted table."""

    t = Table(title="Buttons", expand=True, show_lines=False)
    t.add_column("Visible label", style="white")
    t.add_column("Short selector", style="green")
    for b in buttons:
        t.add_row(b["label"], b["selector"])
    console.print(t)
    console.print(f"[green]{len(buttons)}[/green] button-like elements detected.\n")


def detect_buttons(page):
    """Detect buttons on the page and return their labels, selectors, and locators."""

    sel = (
        "button, "                                   
        "input[type='button'], input[type='submit'], input[type='reset'], input[type='image'],  "  
        "a[href], "                                 
        "[role='button'], [role='link'], "          
        "*[onclick]"                                
    )

    els = page.locator(sel)

    buttons = []
    for i in range(els.count()):
        el = els.nth(i)
        if not el.is_visible():
            continue

        # try inner text
        label = (el.inner_text() or "").strip()

        # try aria-labelledby
        if not label:
            labelledby = el.get_attribute("aria-labelledby")
            if labelledby:
                parts = []
                for ref in labelledby.split():
                    ref.replace(":", "\\:")
                    node = page.locator(f'[id="{ref}"]')
                    if node.count():
                        parts.append(node.first.inner_text().strip())
                label = " ".join(parts).strip()

        # try aria-label
        if not label:
            label = (el.get_attribute("aria-label") or "").strip()

        # try value or name
        if not label:
            label = (el.get_attribute("value") or el.get_attribute("name") or "").strip()

        if not label:
            label = el.get_attribute("title")

        if not label:
            continue

        tag = el.evaluate("n => n.tagName.toLowerCase()")
        id_attr = el.get_attribute("id") or ""
        class_attr = " ".join((el.get_attribute("class") or "").split()[:3])
        short_sel = f"{tag}{('#'+id_attr) if id_attr else ''}"
        if class_attr:
            short_sel += "." + ".".join(class_attr.split())

        buttons.append({
            "label": label,
            "selector": short_sel,
            "locator": el,
        })
    print_buttons(buttons)

    return buttons


def detect_modal(page):
    """Detect if a modal is present on the page."""

    modal_candidates = [
        page.locator("[role='dialog']"),
        page.locator("[aria-modal='true']"),
    ]
    for cand in modal_candidates:
        try:
            cand.first.wait_for(state="visible", timeout=5_000)
            return cand.first
        except TimeoutError:
            continue

    return None


def click_and_wait(locator, page):
    """Click on a button and wait for the page to load."""
    try:
        with page.expect_popup(timeout=5_000) as pop_ctx:
            locator.click(force=True)
        return pop_ctx.value
    except TimeoutError:
        return page

def click_and_wait_for_modal(locator, page):
    """Click on a button and wait for a modal to appear."""
    try:
        locator.click(force=True)
        page.wait_for_load_state('networkidle', timeout=10000)
        time.sleep(3)  # Pause for debugging
        # Check if a modal appeared
        modal_root = detect_modal(page)
        console.print("[green]Modal opened successfully.[/green]")

        return modal_root
    except Exception as e:
        console.print(f"[red]Error clicking button: {e}[/red]")
        return None

