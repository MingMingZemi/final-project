import json
import re

import requests


class JobGenService:
    """
    Service class for interacting with the JobGen API.
    Handles job application, FAQ retrieval, question answering, preferences, and outcome reporting.
    """

    def __init__(self, token_manager):
        """Initialize with a TokenManager instance."""
        self.token_manager = token_manager
        self.jobgen_url = "https://www.jobgen.ai/version-test/api/1.1/wf"
        self.headers = {"Content-Type": "application/json"}

    def error_check(self, response):
        """Raise an exception if the JobGen API response contains an error."""
        if response.get("error"):
            raise Exception(f"Error from JobGen service: {response['error']}")

    def job_apply(self, job_url, job_url_id, platform, company, job_title, description):
        """
        Sends a request to apply for a job.
        Returns the job ID, resume, and cover letter if successful.
        """
        url = f"{self.jobgen_url}/job_apply"
        payload = {
            "job_url": job_url,
            "description": description,
            "cover_letter": "yes",
            "company": company,
            "job_title": job_title,
            "job_url_id": job_url_id,
            "job_portal": platform,
        }
        request_headers = {
            **self.headers,
            "Authorization": f"Bearer {self.token_manager.get_token()}",
        }
        try:
            response = requests.post(url, json=payload, headers=request_headers)
            if response.ok:
                result = response.json().get("response")
                self.error_check(result)
                return (
                    result.get("job_id"),
                    result.get("resume"),
                    result.get("cover_letter"),
                )
        except requests.RequestException as e:
            raise Exception(f"Request failed: {e}")
        return None

    def job_apply_faq(self):
        """Retrieve FAQ data for job applications from the JobGen API."""

        url = f"{self.jobgen_url}/job_apply_faq"
        request_headers = {
            **self.headers,
            "Authorization": f"Bearer {self.token_manager.get_token()}",
        }
        try:
            response = requests.post(url, headers=request_headers)
            if response.ok:
                result = response.json().get("response")
                self.error_check(result)
                return {k: v for k, v in result.items()}
        except requests.RequestException as e:
            raise Exception(f"Request failed: {e}")
        return None

    def job_apply_question(self, question: str):
        """Send an application question to the JobGen API and get an answer."""
        url = f"{self.jobgen_url}/job_apply_question"
        payload = {"question": question}
        request_headers = {
            **self.headers,
            "Authorization": f"Bearer {self.token_manager.get_token()}",
        }
        try:
            response = requests.post(url, json=payload, headers=request_headers)
            if response.ok:
                result = response.json().get("response")
                self.error_check(result)
                return json.loads(result.get("answer")).get("answer")
        except requests.RequestException as e:
            raise Exception(f"Request failed: {e}")
        return None

    def job_apply_preference(self):
        """Retrieve user job application preferences from the JobGen API."""
        url = f"{self.jobgen_url}/job_apply_preference"
        request_headers = {
            **self.headers,
            "Authorization": f"Bearer {self.token_manager.get_token()}",
        }
        try:
            response = requests.post(url, headers=request_headers)
            if response.ok:
                result = response.json().get("response")
                self.error_check(result)
                return {k.lower(): v for k, v in result.items()}
        except requests.RequestException as e:
            raise Exception(f"Request failed: {e}")
        return None

    def job_apply_outcome(self, job_id, application_status, platform, error_code):
        """Report the outcome of a job application to the JobGen API."""
        url = f"{self.jobgen_url}/job_apply_outcome"
        payload = {
            "job_id": job_id,
            "application_status": application_status,
            "platform": platform,
            "error_code": error_code,
        }
        request_headers = {
            **self.headers,
            "Authorization": f"Bearer {self.token_manager.get_token()}",
        }
        try:
            response = requests.post(url, json=payload, headers=request_headers)
            if response.ok:
                result = response.json().get("response")
                self.error_check(result)
        except requests.RequestException as e:
            raise Exception(f"Request failed: {e}")
        return None

    def fetch_preferences(self):
        """Fetch and parse user job preferences."""
        preferences = self.job_apply_preference()
        print(preferences)
        if preferences:
            job_position = preferences.get("target_role")
            job_location = preferences.get("location")
            city = preferences.get("city")
            job_location = city
            salary = preferences.get("expected_salary") or "0"
            # Extract numeric part of salary (e.g., 'AUD 80,000' -> '80000')
            match = re.search(r"\d[\d,]*", salary)
            if match:
                salary = match.group().replace(",", "")
            return job_position, job_location, salary
        else:
            print("Could not fetch user preferences.")
            return None, None, None

    def get_token_manager(self):
        """
        Return the associated TokenManager instance.
        """
        return self.token_manager

    def get_job_apply_data(self, job_info):
        """
        Extract job application data from job_info dict and apply for the job.
        """
        payload = self.job_apply(
            job_url=job_info.get("link"),
            job_url_id=job_info.get("job_url_id"),
            platform=job_info.get("platform"),
            company=job_info.get("company"),
            job_title=job_info.get("title"),
            description=job_info.get("description"),
        )
        return payload


def jobgen_generate_token(email):
    """Generate a JWT token for the given email using the JobGen API."""
    url = "https://www.jobgen.ai/version-test/api/1.1/wf/jobgen_generate_token"
    payload = {"email": email}
    try:
        response = requests.post(url, json=payload)
        if response.ok:
            if response.json().get("response").get("error") is None:
                result = response.json().get("response").get("jwt_token")
                return result
            else:
                raise Exception("Email is invalid")
    except requests.RequestException as e:
        raise Exception(f"Request failed: {e}")
    return None
