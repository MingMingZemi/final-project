# Data Models Documentation

This document provides a comprehensive overview of the data models, database schema, and data structures used in the JobGen application automation system.

## Overview

JobGen uses a combination of:

- **SQLite Database** for persistent storage of job applications and account credentials
- **Pydantic Models** for data validation and type safety
- **Enumerated Types** for standardized error handling
- **Thread-local connections** for concurrent database access

## Database Schema

### SQLite Database Configuration

```sql
-- Database optimizations
PRAGMA journal_mode=WAL;        -- Write-Ahead Logging for better concurrency
PRAGMA busy_timeout = 5000;     -- 5-second timeout for locked database
```

### Table: `job_listings`

Stores information about job applications that have been processed.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique identifier for each job listing |
| `email` | TEXT | NOT NULL | User's email address |
| `link` | TEXT | UNIQUE | Job posting URL (prevents duplicate applications) |
| `job_title` | TEXT | | Job position title |
| `company` | TEXT | | Company name |
| `location` | TEXT | | Job location |
| `job_description` | TEXT | | SHA-256 hash of job description (for duplicate detection) |
| `salary` | TEXT | | Salary information or "Unknown" |

**Example Record:**

```sql
INSERT INTO job_listings VALUES (
    1,
    'user@example.com',
    'https://linkedin.com/jobs/view/12345',
    'Software Engineer',
    'Tech Corp',
    'Sydney, NSW',
    'a1b2c3d4e5f6...', -- SHA-256 hash
    '$80,000 - $100,000'
);
```

### Table: `job_accounts`

Stores credentials for external job sites to enable automated login.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique identifier for each account |
| `email` | TEXT | NOT NULL | User's email address |
| `password` | TEXT | NOT NULL | Account password |
| `company` | TEXT | NOT NULL | Company/site name |

**Example Record:**

```sql
INSERT INTO job_accounts VALUES (
    1,
    'user@example.com',
    'encrypted_password',
    'seek.com.au'
);
```

## Pydantic Data Models

### JobInfo Model

Represents comprehensive job listing information scraped from job sites.

```python
class JobInfo(BaseModel):
    title: str              # Job position title
    company: str            # Company name
    location: str           # Job location
    salary: int             # Salary amount
    description: str        # Full job description
    link: str              # Job posting URL
    job_url_id: int        # Platform-specific job ID
    has_quick_apply: bool  # Whether job supports quick apply
    platform: str          # Source platform (LinkedIn, SEEK, etc.)
    company: str           # Company name (duplicate field)
```

**Example Usage:**

```python
job = JobInfo(
    title="Senior Python Developer",
    company="TechCorp Australia",
    location="Melbourne, VIC",
    salary=95000,
    description="We are seeking an experienced Python developer...",
    link="https://linkedin.com/jobs/view/12345",
    job_url_id=12345,
    has_quick_apply=True,
    platform="LinkedIn"
)
```

### JobPreferences Model

Defines user's job search criteria and filter parameters.

```python
class JobPreferences(BaseModel):
    job_position: str       # Desired job title/role
    job_location: str       # Preferred location
    date_posted: int        # Days since posting (filter)
    salary: int            # Minimum salary requirement
```

**Example Usage:**

```python
preferences = JobPreferences(
    job_position="Software Engineer",
    job_location="Sydney",
    date_posted=7,  # Jobs posted within 7 days
    salary=80000
)
```

## Error Handling Models

### JobError Enumeration

Standardized error codes for job application automation failures.

```python
class JobError(str, Enum):
    ERR_FORM_BLOCKED = "ERR_FORM_BLOCKED"           # CAPTCHA or form protection
    ERR_LOGIN_REQUIRED = "ERR_LOGIN_REQUIRED"       # Authentication needed
    ERR_SUBMIT_FAILED = "ERR_SUBMIT_FAILED"         # Form submission failed
    ERR_SITE_TIMEOUT = "ERR_SITE_TIMEOUT"           # Page load timeout
    ERR_UNKNOWN = "ERR_UNKNOWN"                     # Unclassified error
    ERR_MISSING_DATA = "ERR_MISSING_DATA"           # Required data unavailable
    ERR_ELEMENT_NOT_FOUND = "ERR_ELEMENT_NOT_FOUND" # UI element not found
```

## Database Service Operations

### Core Database Methods

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `check_job_applied()` | Prevent duplicate applications | `description: str` | `bool` |
| `store_job_info()` | Save job application record | Job details | `None` |
| `add_new_job_account()` | Store site credentials | `email, password, company` | `None` |
| `check_job_account_exists()` | Verify account exists | `email, company` | `bool` |
| `get_job_account()` | Retrieve credentials | `email, company` | `str` or `None` |
| `clear_database()` | Clear all records | None | `None` |
| `hash_description()` | Generate content hash | `description: str` | `str` |

### Thread Safety Features

- **Thread-local connections**: Each thread maintains its own database connection
- **WAL mode**: Write-Ahead Logging for concurrent read/write operations
- **Retry mechanism**: Exponential backoff for locked database scenarios
- **Timeout handling**: 30-second connection timeout with 5-second busy timeout

## Data Flow Architecture

```mermaid
graph TD
    A[Job Scraping] --> B[JobInfo Model]
    B --> C[AI Content Generation]
    C --> D[Job Application]
    D --> E{Success?}
    E -->|Yes| F[Store in job_listings]
    E -->|No| G[Log Error Code]
    H[User Preferences] --> I[JobPreferences Model]
    I --> J[Search Filters]
    K[Account Management] --> L[job_accounts Table]
    L --> M[Automated Login]
```

## Data Validation Rules

### JobInfo Validation

- All string fields must be non-empty
- `salary` must be positive integer
- `link` must be valid URL format
- `platform` must be recognized job site

### JobPreferences Validation

- `job_position` and `job_location` required
- `date_posted` must be positive integer (days)
- `salary` must be non-negative

### Database Constraints

- `job_listings.link` must be unique (prevents duplicate applications)
- `job_listings.email` and `job_accounts.email` must be valid email format
- `job_description` stored as SHA-256 hash for efficient duplicate detection
