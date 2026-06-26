### Developer Setup Guide

This guide covers local development setup, running the agent in dev mode, preparing browser storage states, testing with real or controlled job postings, debugging AI output, and running unit/integration tests.

The agent is a Python Playwright app that automates job search and application across LinkedIn and SEEK. It integrates with JobGen’s backend to fetch user preferences and tailored assets, and uses OpenAI for reasoning and local embeddings for matching.

### Prerequisites

- Python 3.10+ recommended (3.8+ supported)
- OpenAI API key
- A JobGen test account email (used to generate a JWT)
- Authenticated browser storage states for LinkedIn and SEEK
- macOS/Linux recommended (Windows WSL works)

Optional (Docker-based dev):

- Docker 24+
- Docker Compose

### 1. Clone and bootstrap

```bash
git clone git@github.com:unsw-cse-comp99-3900/capstone-project-25t2-3900-w18b-cherry-1.git
cd capstone-project-25t2-3900-w18b-cherry-1
python3 -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install
```

### 2. Environment configuration

Create a `.env` file in the repo root:

```bash
cat > .env << 'EOF'
DB_NAME=./JobGen.db
PASSWORD=ChangeMe123!
OPENAI_API_KEY=your-openai-api-key
HF_API_KEY=your-hf-api-key
EOF
```

- The agent obtains a JobGen JWT by calling the test API with the email you pass to the program at runtime. If the email is not known to JobGen (test env), token generation will fail.
- The database file must be readable/writable by your user. If you change `DB_NAME`, update the volume mount in Docker too.

### 3. Prepare authenticated storage states (LinkedIn and SEEK)

The agent runs inside Playwright with pre-authenticated storage state files. You must create them once on your machine:

```bash
cd src
python -m contexts.helper
# Log in to LinkedIn or SEEK in the browser window, then resume in the inspector to save the session.
# This saves storage state to storage_states/linkedin_storage_state.json or storage_states/seek_storage_state.json
```

### 4. Running in development mode (locally)

The main entrypoint is `src/main.py`. It expects a single CLI argument: the JobGen-registered email.

```bash
cd src
python -m main "your_test_email@example.com"
```

- Browser is launched non-headless by default.
- Rich console logging prints milestones and LLM prompts/answers during form filling.

### 5. Running with Docker (optional)

```bash
docker compose build
docker compose run --rm jobgenagent python -m main "your_test_email@example.com"
```

The compose file mounts:

- `./JobGen.db` → `/app/src/JobGen.db`
- `./src/storage_states` → `/app/src/storage_states`

Make sure both storage state files exist on your host before running.

### 6. Testing with controlled job postings

- Preferences are fetched from JobGen backend. Ensure your test account has simple preferences (e.g., role: “Software Engineer”, location: “Sydney”).
- `date_posted` is set to 3 days in `src/main.py` for fresh postings.
- To test LinkedIn only or SEEK only, comment out the other in `src/main.py`.
- For dry-run, run until the final confirmation and then close the window to avoid submitting.
- Reset local state between runs by clearing the SQLite DB or recreating storage states if sessions expire.

### 7. Debugging AI output and browser automation

- Form-filling helpers print constructed prompts and the LLM’s answers.
- Insert `page.pause()` at critical points to open the Playwright inspector.
- Temperatures are specified in `OpenAIService` calls; you can temporarily reduce them for more deterministic outputs during debugging.
- Common issues: missing/invalid `OPENAI_API_KEY`, invalid JobGen email, `DB_NAME` not set, stale storage states.

### 8. Running unit and integration tests

- Use `pytest` for unit/integration tests.
- Install dev dependencies:
  ```bash
  pip install pytest pytest-playwright responses requests-mock
  python -m playwright install
  ```
- Run all tests:
  ```bash
  pytest
  ```
- Avoid real submissions; mock `job_apply_outcome` and terminate before final submit.

### 9. Useful commands

```bash
# Create or refresh LinkedIn storage state (interactive)
cd src && python -m contexts.helper

# Inspect the SQLite DB
sqlite3 JobGen.db '.tables'
sqlite3 JobGen.db 'select * from job_listings limit 5;'

# Run the agent locally
cd src && python -m main "your_test_email@example.com"

# Run with Docker
docker compose build && docker compose run --rm jobgenagent python -m main "your_test_email@example.com"
```

### 10. Where things live (for reference)

- Entrypoint: `src/main.py`
- Browser/bootstrap: `src/contexts/helper.py`
- Job boards: `src/protocol/Linkedin.py`, `src/protocol/SEEK.py`
- External apply: `src/protocol/external_apply.py`
- Form filling: `src/contexts/form_filler/*`
- Matching (LLM + embeddings): `src/contexts/matcher.py`, `src/models/*`
- JobGen integration: `src/contexts/jobgen_service.py`, `src/contexts/token_manager.py`
- Persistence: `src/contexts/db_services.py` (requires `DB_NAME`)
- Storage states: `src/storage_states/*.json`

If anything in this guide drifts from the code, prefer the code as the source of truth and update this document accordingly.
