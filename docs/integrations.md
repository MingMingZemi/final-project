# Integrations Guide

This document explains how the agent integrates with external job boards (LinkedIn, SEEK, etc.), how DOM selectors are mapped for form autofill, and how to add a new job board integration.

## Supported Integrations

- **LinkedIn**: Automated job search and application via Playwright browser automation. Uses authenticated storage state for session persistence.
- **SEEK**: Automated job search and application via Playwright. Also uses storage state for login.

## Adding a New Job Board Integration (e.g., Glassdoor)

Suppose you want to add support for Glassdoor. Here are the steps and files to add or modify:

1. **Add a protocol module**

   - Create: `src/protocol/Glassdoor.py`
   - Implement: `apply_to_glassdoor_job(page, ...)` and any helper functions.

2. **Add a form filler helper**

   - Create: `src/contexts/form_filler/glassdoor_apply_helper.py`
   - Define: selector mappings and autofill logic for Glassdoor forms.

3. **Update the main entrypoint**

   - Edit: `src/main.py`
   - Add logic to detect Glassdoor jobs and call `apply_to_glassdoor_job`.

4. **Add or update tests**

   - Create: `tests/test_glassdoor_apply.py`
   - Add test cases for the new integration.

5. **Document storage state or API requirements**
   - If Glassdoor requires login, add instructions for generating a storage state file (see `docs/development.md`).

### Example File Structure for Glassdoor Integration

```
src/
  protocol/
    Glassdoor.py
  contexts/
    form_filler/
      glassdoor_apply_helper.py
main.py (update logic)
tests/
  test_glassdoor_apply.py
```

## Notes

- All browser automation is Playwright-based; no direct API scraping is used for job boards.
- If a job board introduces CAPTCHAs or anti-bot measures, manual intervention may be required.
- Keep selector mappings up to date as job board UIs change.
