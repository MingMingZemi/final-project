# COMP3900 Capstone Project (101) - AI Agent: Autonomous Job Search & Application

An Agent that streamlines job application processes using AI, to generate tailored resumes and cover letters and autonomously apply to jobs on platforms such as LinkedIn and Seek.

### Core Features:

1. Job Scraper for LinkedIn & Seek
2. Tailored resume and cover letter for each application
3. Job Filtering using semantic matching (Local LLM Model)
4. Automated Form Filling and Submission
5. Logging of application to Jobgen.AI backend

## System Architecture Diagram

![System Architecture](docs/images/SystemArchitecture.png)

## Getting Started

### Prerequisites:

- **Python** 3.8+
- **Docker** 24+
- **Docker Compose**
- **Playwright** (installed with **`pip install playwright`**)
- Access to the project's **`.env`** file
- Storage state files for
  - `linkedin_storage_state.json`
  - `seek_storage_state.json`

### 1️⃣ Clone with SSH

```bash
git clone git@github.com:unsw-cse-comp99-3900/capstone-project-25t2-3900-w18b-cherry-1.git
cd capstone-project-25t2-3900-w18b-cherry-1
```

### 2️⃣ Prep .env file

First, in the project root, create a file called **`.env`**.
<br>
Put your environment secrets into .env file and fill them up.

```bash
DB_NAME="<Fill with database name>"
PASSWORD="<Fill with default password to make new accounts if needed>"
OPENAI_API_KEY="<Fill with openai api key>"
HF_API_KEY="Fill with huggingface api key"
```

### 3️⃣ Setting up browser storage states

When in the project root first **`cd`** into the **`src`** folder.

```bash
cd src
```

Now, run this command in your terminal to open playwright and save the linkedin storage state file:

```bash
python -m contexts.create_storagestate_linkedin
```

When the browser opens, login with the linkedin account and once logged in, hit the play button on playwright. The program will close and the storage state will be saved.
<br>
Now repeat this step for seek by running:

```bash
python -m contexts.create_storagestate_seek
```

### 4️⃣ Build the docker image

```bash
docker compose build
```

### 5️⃣ Run the agent

Once the image has been built, you can run the agent with the email that has been registered on Jobgen.ai with:

```bash
docker compose run --rm jobgenagent python -m main "<insert jobgenai registered email>"
```

For example:

```bash
docker compose run --rm jobgenagent python -m main "testjobgenai@gmail.com"
```

## Testing Approach and Coverage

Given the unique nature of our project, and as discussed with our tutor and client, testing will be difficult and has to be done manually.

We have written test files to test the functionality of all the components in our project which are:

- LinkedIn job data scraping
- Seek job data scraping
- LinkedIn easy apply form filling
- Seek quick apply form filling
- External site logging in and pagination
- External site form filling

Additionally, in the project root we have a test folder which will run a pytest test for testing of our clients api endpoints which was crucial during development due to the constant changes made to the api.

Due to the tests being manuaal, they need to be run individually. To run the api tests you can simply run this command in the project root:

```bash
pytest tests/test_jobgen_api.py -vv
```

---

For Seek scraping you can run:

```bash
 pytest -s -q -k seek_scrape_no_apply -m e2e
```

You will then see the job information for each job successfully scraped and printed to the terminal. All 22 jobs on the page will be scraped, then previously applied jobs will be deleted for the service account.

---

For LinkedIn scraping you can run:

```bash
pytest -s -q -k linkedin_scrape_no_apply -m e2e
```

The file will then scraped the linked in jobs and print the job information to the terminal.

---

For Seek form filling there are preset job urls to test. You can edit that in the file if you want to test a different set of jobs:

```bash
tests/test_seek_form_filling.py
```

The are already a set of 4 jobs so you can run:

```bash
pytest tests/test_seek_form_filling.py
```

---

For LinkedIn form filling there are preset job urls to test. You can edit that in the file if you want to test a different set of jobs:

```bash
tests/test_linkedin_form_filling.py
```

The are already a set of 4 jobs so you can run:

```bash
pytest tests/test_linkedin_form_filling.py
```

After running this command, there wil be a playwright controller pop up. You will have to hit play to begin form filling.

---

For External logging in pagination and form filling you can run:

For registration:

```bash
pytest -s -q -k test_apply_external_with_registration -m e2e
```

and with login:

```bash
pytest -s -q -k test_apply_external_with_login -m e2e
```
