## Architecture Overview

This backend agent automates job discovery and applications across LinkedIn and SEEK. It integrates with the JobGen backend API to fetch user preferences and receive tailored resume and cover letter assets, and with LLMs to reason about page structure and fill application forms. Browser automation is powered by Playwright.

The system runs as a long-lived agent process started with a user email. It authenticates to JobGen, retrieves preferences, searches job boards, evaluates job fit, and applies via either quick/easy-apply or external forms. Outcomes are reported back to JobGen and deduplicated locally in SQLite.

### Key Modules (code map)

- Entry point
  - `src/main.py`: boots Playwright, creates `TokenManager`, `JobGenService`, launches `SEEK` and `Linkedin` flows.

- External integrations
  - `contexts/jobgen_service.py` (`JobGenService`): HTTP client to JobGen API endpoints (`job_apply_preference`, `job_apply`, `job_apply_faq`, `job_apply_question`, `job_apply_outcome`, `jobgen_generate_token`).
  - `models/openai_service.py` (`OpenAIService`): OpenAI Chat Completions (model `gpt-4o`) used for element selection, question answering, and option picking.
  - `models/local_models.py` (`LocalModel`): SentenceTransformer embeddings for skill similarity and matching.

- Job boards (protocols)
  - `protocol/SEEK.py` (`SEEK`): search, scrape, evaluate, and apply on SEEK (quick apply vs external apply).
  - `protocol/Linkedin.py` (`Linkedin`): search, scrape, evaluate, and apply on LinkedIn (Easy Apply vs external apply).
  - `protocol/external_apply.py` (`apply_external`): generic external-website application handler.

- Form filling & navigation
  - `contexts/form_filler/fill_type_helpers.py`: field detection and LLM-backed filling for text, textarea, select/combobox, radio/checkbox; file uploads.
  - `contexts/form_filler/linkedin_apply_helper.py`, `contexts/form_filler/seek_apply_helper.py`: site-specific orchestration for Easy/Quick Apply flows.
  - `contexts/pagination/*`: detect buttons, textboxes, modals; walk flows toward forms and submission.

- Matching & orchestration helpers
  - `contexts/matcher.py` (`Matcher`): extracts skills via LLM tool calls, computes fit score using embeddings; used to gate applications.
  - `contexts/helper.py`: Playwright bootstrap and small utilities.
  - `contexts/token_manager.py` (`TokenManager`): obtains and refreshes JobGen JWT for authenticated API calls.

- Persistence
  - `contexts/db_services.py` (`DB_services`): SQLite persistence for deduping applied listings and storing per-company credentials.

### Runtime Components

- Browser automation: Chromium via Playwright contexts with pre-authenticated storage states (`src/storage_states/*`).
- LLMs: OpenAI `gpt-4o` for reasoning and form filling; local SentenceTransformer for similarity.
- HTTP services: JobGen API for preferences, tailored assets, FAQs, Q&A, and outcome logging.
- Local DB: SQLite database configured by `DB_NAME` environment variable.

## Data Model and Database Schema

SQLite is used for two concerns: deduplication of job applications and storage of site accounts created by the agent.

- `job_listings`
  - `email`: user identity for whom the agent applied
  - `link`: unique job link
  - `job_title`, `company`, `location`, `salary`
  - `job_description`: SHA-256 hash of the full job description used for dedupe

- `job_accounts`
  - `email`: user identity
  - `password`: credential used for the company portal (from `.env` fallback or JobGen data)
  - `company`: canonicalized employer/portal name

Schema (effective) created by `contexts/db_services.py`:

```sql
CREATE TABLE IF NOT EXISTS job_listings(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT NOT NULL,
  link TEXT UNIQUE,
  job_title TEXT, company TEXT, location TEXT,
  job_description TEXT, salary TEXT
);

CREATE TABLE IF NOT EXISTS job_accounts(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT NOT NULL, password TEXT NOT NULL, company TEXT NOT NULL
);
```

## Orchestration Flow (high-level)

1. Start agent with user email (`src/main.py`).
2. Generate JobGen JWT via `TokenManager` → `jobgen_generate_token`.
3. Fetch preferences via `JobGenService.job_apply_preference()` (role, location, expected salary).
4. Launch Playwright and storage states for SEEK and LinkedIn.
5. For each board:
   - Search by preferences.
   - Iterate job postings; skip if `DB_services.check_job_applied()` is true.
   - Call `JobGenService.job_apply(...)` with scraped job metadata to receive `job_id`, `resume_url`, `cover_letter_url`.
   - Gate with `Matcher.job_matching(resume_url, description)` using LLM skill extraction + embeddings.
   - Apply:
     - Easy/Quick Apply: site-specific helper fills and submits.
     - External Apply: `apply_external` navigates/registers/logs in and fills forms with LLM assistants.
   - Report result to JobGen via `job_apply_outcome(job_id, status, platform, error_code)`.
   - Store applied listing locally for dedupe.

## Interaction Flows

Note: The Chrome Extension and public Backend API are external to this repo. The agent integrates with the Backend API (JobGen) as described below.

- Chrome Extension → Backend API
  - Extension collects user profile, preferences, and triggers the application workflow via Backend API.
  - Backend issues a JWT for the user email (consumed by the agent). This is represented here by `jobgen_generate_token(email)`.

- Backend API → AI Model
  - Backend (JobGen) generates tailored assets (resume and cover letter) per job via `job_apply`. The agent sends job link, ID, portal, company, title, and description; receives `job_id`, `resume_url`, `cover_letter_url`.
  - Separately, the agent uses OpenAI `gpt-4o` for dynamic form reasoning and `LocalModel` embeddings for skill matching.

- Backend → Job Boards
  - Playwright automates browsing/search on LinkedIn and SEEK using authenticated storage states.
  - The agent detects Easy/Quick Apply vs external flows and proceeds accordingly.

- Job Boards → Application Tracking
  - Success/failure is reported back to JobGen via `job_apply_outcome` with platform and error code.
  - Locally, `job_listings` records are inserted with a hash of the job description to avoid re-applying.

## Message Queue

There is no message queue in the current implementation. The agent operates as a synchronous, single-process orchestrator. If scaling to multiple users or higher throughput, consider introducing a queue (e.g., Redis, SQS) to fan out job-apply tasks, coordinate retries, and track statuses asynchronously.

## Configuration and Secrets

- `.env`
  - `DB_NAME`: SQLite database path
  - `PASSWORD`: default password used when creating external accounts
  - `OPENAI_API_KEY`: required for `OpenAIService`
  - `HF_API_KEY`: optional, used by `LocalModel`

- Storage states: `src/storage_states/{linkedin,seek}_storage_state.json` contain authenticated browser sessions.

## Error Handling

- Typed error codes via `models/job_models.JobError` used for consistent `job_apply_outcome` reporting.
- Retries and timeouts are applied around navigation and scraping operations.
- Dedupe avoids repeated applications by hashing full descriptions.

## Observability

- Console logging via `rich` for step-by-step traces during scraping and application.
- Outcome reporting centralized through the JobGen API.

## Diagram Placeholder

![System Architecture](docs/images/SystemArchitecture.png)