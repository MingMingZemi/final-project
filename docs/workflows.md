## Step-by-Step Workflow Explanation

### 1. Job Scraping & Search

1. **User gets ready for job search** by entering keywords, location, and filters in the UI.
2. **Backend service queries multiple job boards** (e.g., LinkedIn, Indeed) using web scraping or public APIs.
3. **Scraped job data is normalized** and stored in the database.

**Sequence Diagram:**

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant JobBoard

    User->>Frontend: Enter search criteria
    Frontend->>Backend: Send search request
    Backend->>JobBoard: Scrape/query jobs
    JobBoard-->>Backend: Return job listings
    Backend->>Frontend: Send normalized results
```

---

### 2. Form Autofill & Submission

1. **System chooses to apply** for a job.
2. **System retrieves application form** from the job board.
3. **Relevant fields are autofilled** using user's profile and tailored resume.
4. **System submits** the application.

**Sequence Diagram:**

```mermaid
sequenceDiagram
    participant Frontend
    participant Backend
    participant JobBoard

    System->>Frontend: Click apply
    Frontend->>Backend: Request application form
    Backend->>JobBoard: Fetch form
    JobBoard-->>Backend: Return form fields
    Backend->>Frontend: Autofill form
    Frontend->>Backend: Display autofilled form
    Backend->>Frontend: Submit application
    Frontend->>Backend: Submit data
    Backend->>JobBoard: Submit application
```

