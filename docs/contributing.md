# Contributing Guidelines

This document outlines the standards and processes when contributing to this project.  

## Coding Standards

- **Style**:
  - Follow [PEP 8](https://peps.python.org/pep-0008/) for Python code.
  - Keep functions small and focused and avoid excessive nesting.
  - Use descriptive variable and function names (e.g., `launch_browser_context()` instead of `lb()`).
- **Comments & Docstrings**:
  - Used [PEP 257](https://peps.python.org/pep-0257/) docstrings for all public functions/classes.
  - Added inline comments for complex logic.

## Branch Naming Conventions

We use **JIRA issue keys** for branch names.  

Examples:
<br>
W18BCHERRY-32-form-filling-external
<br>
W18BCHERRY-45-add-login-auth
<br>
W18BCHERRY-58-update-readme

**Rules**:
- Always branch from `main`.
- Keep branch names lowercase (except the JIRA key, which remains uppercase).
- Use hyphens to separate words in the description.

## Pull Requests

- **Before creating a PR**:
  - Merge `main` into your branch to resolve conflicts locally.
  - Perform manual test.
  - Verify code style and linting
- **PR Title**:
  - Match the JIRA issue key.
- **PR Description**:
  - Include:
    - Brief description of changes.
- **Review Process**:
  - Assign at least **1-2 reviewers** from the team.
- **Merging**:
  - Merge with commits to check individual changes

## Running Tests Before PR
Before merging into main, we run a test with 2-3 developers to check the work completed.
<br>
There isn't much test suites that can be done, so we generally run testing on specific job links that can be seen in testing.md.
<br>
Each new test invovles updates on new edge cases found, and testing the previous easy apply functions.

## Linting
We used a popular python linter called Ruff, and linting was done before committing our changes. You can run the linter using:
```bash
ruff check .
```