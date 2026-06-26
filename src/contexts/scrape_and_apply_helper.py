from rich.console import Console

console = Console()

def safe_get_text(page, selector: str) -> str:
    """Safely get text content from a page element."""
    try:
        page.wait_for_selector(selector, timeout=5000)
        return page.locator(selector).first.text_content().strip()
    except Exception:
        return "Unknown"

def print_job_info(job_info: dict):
    """Print job details in a formatted way."""
    console.print("\n" + "=" * 80)
    console.print("[bold cyan]JOB DETAILS[/bold cyan]")
    console.print(f"[bold]Title:[/bold] {job_info.get('title', 'Unknown')}")
    console.print(f"[bold]Company:[/bold] {job_info.get('company', 'Unknown')}")
    console.print(f"[bold]Location:[/bold] {job_info.get('location', 'Unknown')}")
    console.print(f"[bold]Application Type:[/bold] {'Easy Apply' if job_info.get('easy_apply', False) else 'External'}")
    console.print(f"[bold]URL:[/bold] {job_info.get('link', 'Unknown')}")
    console.print(f"[bold]Description Preview:[/bold] {job_info.get('description', 'No description available')}")
