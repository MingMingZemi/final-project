## Scope and goals

This document defines how we will test the agent across integration layers with a focus on Playwright-driven DOM interactions.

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
