## Overview

This agent is a containerized Python Playwright application that logs into LinkedIn and SEEK using pre-authenticated storage states, discovers suitable jobs, and applies using tailored assets from JobGen. It is invoked with a single required argument: the JobGen-registered email.

- Entrypoint: `python -m main "<email>"`
- Container image: built from `Dockerfile` using the Playwright base image with Chrome/Chromium installed
- Browser: Playwright Chromium; the repo includes an `xdisplay` helper to start a virtual X server if you need non-headless Chrome inside containers
- Persistence: SQLite file specified via `DB_NAME`
- Secrets: `OPENAI_API_KEY`, optional `HF_API_KEY`, `PASSWORD` (default for external registrations)
- Auth sessions: `src/storage_states/linkedin_storage_state.json` and `src/storage_states/seek_storage_state.json`

Important behavior from code:

- `src/main.py` currently launches Playwright non-headless (`headless=False`).
- The program terminates after completing SEEK and LinkedIn flows. This fits best as a job-style workload (on-demand or scheduled), not an always-on HTTP service.

## Prerequisites

- Container registry access (GCP Artifact Registry)
- GitHub repository with CI/CD permissions
- JobGen test/production account email to pass to the program
- Pre-generated Playwright storage states for LinkedIn and SEEK
- Environment variables:
  - `DB_NAME` (e.g., `/data/JobGen.db` or `/tmp/JobGen.db`)
  - `OPENAI_API_KEY` (required)
  - `PASSWORD` (used when creating external accounts)
  - `HF_API_KEY` (optional)

## Building the image

Build using Docker Compose (recommended):

```bash
docker compose build
```

Alternatively, build with Docker directly:

```bash
docker build -t jobgenagent:latest .
```

Notes:

- The `Dockerfile` installs Playwright browsers (`chromium`, `chrome`) and sets the container `ENTRYPOINT` to `python -m main`.
- For non-headless Chrome inside containers, use the `xdisplay` wrapper (`/usr/local/bin/xdisplay`).

### Preparing storage states (one-time)

Run these locally or on a machine with a visible browser to produce the authenticated sessions used in production:

```bash
cd src
python -m contexts.create_storagestate_linkedin.py
# Log in to LinkedIn in the opened browser, then resume the script to save: storage_states/linkedin_storage_state.json

python -m contexts.create_storagestate_seek.py
# Log in to SEEK; the script will save: storage_states/seek_storage_state.json
```

Copy both files to `src/storage_states/` in the environment where the agent runs.

## Runtime configuration

- Command/args: the program expects a single CLI arg (email). Example:
  - `python -m main "user@example.com"`
- Storage states:
  - Must exist at runtime at `src/storage_states/{linkedin,seek}_storage_state.json` inside the container.
  - Provide via: image bake, mounted secrets, or a volume.

## Deploying on Google Cloud

This guide focuses on running the agent on Google Cloud using a Compute Engine VM with Docker/Docker Compose. For build and run commands, refer to the README.

### Build and run directly on a Compute Engine VM

1. Provision a VM

- Ubuntu 22.04 LTS
- n2-standard-2 (2 vCPU, 8 GB RAM) or larger
- Only SSH ingress required

2. Install Docker and Docker Compose

- Use Docker’s official install docs for Ubuntu
- Verify: `docker --version` and `docker compose version`

3. Transfer repo, `.env`, and storage states

- Clone the repository on the VM
- Create `.env` as per `docs/env.md`
- Ensure `src/storage_states/linkedin_storage_state.json` and `src/storage_states/seek_storage_state.json` exist

4. Build and run

- Build the image:
  ```bash
  docker compose build
  ```
- Run the agent (pass the JobGen-registered email as the sole argument):
  ```bash
  docker compose run --rm jobgenagent python -m main "user@example.com"
  ```

5. Scheduling (optional)

- Use a cron job on the VM to run the agent on a cadence

## Logging and monitoring

- Application logs are written to stdout/stderr (via `rich` console) and captured by Google Cloud Logging (formerly Stackdriver).
- Recommended log fields to monitor: start/end markers of SEEK/LinkedIn flows, exceptions during navigation or form filling, `job_apply_outcome` reports
- Consider adding structured logging (JSON) and unique run IDs for correlation
- Alerts: create alerts on error-rate thresholds and task failures/timeouts
