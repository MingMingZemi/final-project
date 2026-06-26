import json

import requests

test_email = "testjobgenai@gmail.com"

def test_jobgen_generate_token_success():
    """Test that jobgen_generate_token returns a valid JWT token"""
    
    url = "https://www.jobgen.ai/version-test/api/1.1/wf/jobgen_generate_token"
    test_email = "testjobgenai@gmail.com"
    payload = {"email": test_email}
    
    response = requests.post(url, json=payload)
    assert response.status_code == 200
    
    response_data = response.json()    
    response_body = response_data["response"]

    assert response_body.get("error") is None
    
    token = response_body.get("jwt_token")
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0

def test_jobgen_generate_token_failure():
    """Test that jobgen_generate_token returns an error for invalid email"""
    
    url = "https://www.jobgen.ai/version-test/api/1.1/wf/jobgen_generate_token"
    invalid_email = "invalid_email_format"
    payload = {"email": invalid_email}

    
    response = requests.post(url, json=payload)
    assert response.status_code == 200
    
    response_data = response.json()    
    response_body = response_data["response"]

    assert response_body.get("error") is not None


def test_job_apply_faq_success():
    """Test that job_apply_faq returns a dictionary of FAQs when authorized"""
    token_url = "https://www.jobgen.ai/version-test/api/1.1/wf/jobgen_generate_token"
    faq_url = "https://www.jobgen.ai/version-test/api/1.1/wf/job_apply_faq"

    token_resp = requests.post(token_url, json={"email": test_email})
    assert token_resp.status_code == 200
    token = token_resp.json()["response"]["jwt_token"]
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    resp = requests.post(faq_url, headers=headers)
    assert resp.status_code == 200
    body = resp.json()["response"]
    assert isinstance(body, dict)
    if "error" in body:
        assert body.get("error") is None


def test_job_apply_question_success():
    """Test that job_apply_question returns an answer payload when authorized"""
    token_url = "https://www.jobgen.ai/version-test/api/1.1/wf/jobgen_generate_token"
    qa_url = "https://www.jobgen.ai/version-test/api/1.1/wf/job_apply_question"

    token_resp = requests.post(token_url, json={"email": test_email})
    assert token_resp.status_code == 200
    token = token_resp.json()["response"]["jwt_token"]

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {"question": "What is 2 + 2?"}
    resp = requests.post(qa_url, json=payload, headers=headers)
    assert resp.status_code == 200
    body = resp.json()["response"]
    answer_raw = body.get("answer")
    assert answer_raw is not None
    parsed = json.loads(answer_raw) if isinstance(answer_raw, str) else answer_raw
    assert isinstance(parsed, dict)
    assert isinstance(parsed.get("answer"), str)
    assert len(parsed.get("answer")) > 0


def test_job_apply_with_dummy_payload_returns_documents():
    """Test job_apply returns generated documents even with dummy/example data"""
    token_url = "https://www.jobgen.ai/version-test/api/1.1/wf/jobgen_generate_token"
    apply_url = "https://www.jobgen.ai/version-test/api/1.1/wf/job_apply"
    token_resp = requests.post(token_url, json={"email": test_email})
    assert token_resp.status_code == 200
    token = token_resp.json()["response"]["jwt_token"]
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "job_url": "https://example.com/job/123",
        "description": "This is a dummy description for testing purposes.",
        "cover_letter": "yes",
        "company": "Example Company",
        "job_title": "Example Engineer",
        "job_url_id": "dummy-id-123",
        "job_portal": "LinkedIn",
    }
    resp = requests.post(apply_url, json=payload, headers=headers)
    assert resp.status_code == 200
    body = resp.json()["response"]
    assert isinstance(body, dict)
    assert body.get("error") is None
    assert "cover_letter" in body
    assert "resume" in body
    assert isinstance(body["cover_letter"], str)
    assert isinstance(body["resume"], str)
    assert body["cover_letter"].startswith("http")
    assert body["resume"].startswith("http")


def test_job_apply_preference_success():
    """Test that job_apply_preference returns a preferences dictionary when authorized"""
    token_url = "https://www.jobgen.ai/version-test/api/1.1/wf/jobgen_generate_token"
    pref_url = "https://www.jobgen.ai/version-test/api/1.1/wf/job_apply_preference"
    token_resp = requests.post(token_url, json={"email": test_email})
    assert token_resp.status_code == 200
    token = token_resp.json()["response"]["jwt_token"]
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    resp = requests.post(pref_url, headers=headers)
    assert resp.status_code == 200
    body = resp.json()["response"]
    assert isinstance(body, dict)
    if "error" in body:
        assert body.get("error") is None


def test_job_apply_outcome_authorized_request():
    """Test that job_apply_outcome endpoint is reachable and returns a response when authorized"""
    token_url = "https://www.jobgen.ai/version-test/api/1.1/wf/jobgen_generate_token"
    outcome_url = "https://www.jobgen.ai/version-test/api/1.1/wf/job_apply_outcome"
    token_resp = requests.post(token_url, json={"email": test_email})
    assert token_resp.status_code == 200
    token = token_resp.json()["response"]["jwt_token"]
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "job_id": "test_job_id",
        "application_status": "applied",
        "platform": "LinkedIn",
        "error_code": "",
    }
    resp = requests.post(outcome_url, json=payload, headers=headers)
    assert resp.status_code == 200
    body = resp.json()["response"]
    assert isinstance(body, dict)