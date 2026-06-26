from enum import Enum

from pydantic import BaseModel


class JobInfo(BaseModel):
    # Pydantic model representing comprehensive job listing information scraped from job sites
    title: str
    company: str
    location: str
    salary: int
    description: str
    link: str
    job_url_id: int
    has_quick_apply: bool
    platform: str
    company: str


class JobPreferences(BaseModel):
    # Pydantic model defining user's job search criteria and filter parameters
    job_position: str
    job_location: str
    date_posted: int
    salary: int


class JobError(str, Enum):
    # Enumeration of standardized error codes for job application automation failures
    ERR_FORM_BLOCKED = "ERR_FORM_BLOCKED"
    ERR_LOGIN_REQUIRED = "ERR_LOGIN_REQUIRED"
    ERR_SUBMIT_FAILED = "ERR_SUBMIT_FAILED"
    ERR_SITE_TIMEOUT = "ERR_SITE_TIMEOUT"
    ERR_UNKNOWN = "ERR_UNKNOWN"
    ERR_MISSING_DATA = "ERR_MISSING_DATA"
    ERR_ELEMENT_NOT_FOUND = "ERR_ELEMENT_NOT_FOUND"
