import os
from io import BytesIO

import pdfplumber
import requests
from dotenv import load_dotenv
from huggingface_hub import HfApi

from models.local_models import LocalModel
from models.openai_service import OpenAIService

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")
hf_api = HfApi(token=HF_API_KEY)


class Matcher:
    """
    Matcher class for extracting skills from resumes and job descriptions,
    and calculating a matching score using all-MiniLM-L6-v2.
    """

    def __init__(self):
        """
        Initialize the Matcher with OpenAI client and local embedding model.
        """
        self.openai = OpenAIService()
        self.embedding_model = LocalModel("all-MiniLM-L6-v2")
        self.MODEL = "gpt-4o"
        self.THRESHOLD = 0.4

    def llm_extract_skills(self, text, type):
        """Use LLM to extract skills from the given text."""
        skill_schema = {
            "name": "extract_skills",
            "description": f"Return a de-duplicated list of up to 10 skills found in the {type}.",
            "parameters": {
                "type": "object",
                "properties": {
                    "skills": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "10 technical skills",
                    }
                },
                "required": ["skills"],
            },
        }
        response = self.openai.create_response_with_tools(
            system_prompt="You are a parser that only outputs JSON via the function schema.",
            user_prompt=f"Here is the {type}. Extract the skills:\n\n{text}",
            tools=[{"type": "function", "function": skill_schema}],
        )
        skills = response["skills"]
        return skills

    def fitting_score(self, cv_text, job_description):
        """Calculate the fitting score between skills extracted from CV and job description."""
        cv_skills = self.llm_extract_skills(cv_text, "resume")
        job_skills = self.llm_extract_skills(job_description, "job description")
        return self.embedding_model.fitting_score(cv_skills, job_skills)

    def job_matching(self, cv_url, job_description):
        """Match CV with job description and return whether the fitting score exceeds threshold."""
        # Fetch the CV PDF from the provided URL
        response = requests.get(cv_url)
        if response.status_code != 200:
            raise ValueError(
                f"Failed to fetch CV from {cv_url}. Status code: {response.status_code}"
            )
        pdf_file = BytesIO(response.content)

        # Extract text from all pages of the PDF
        with pdfplumber.open(pdf_file) as pdf:
            cv_text = "\n".join(page.extract_text() for page in pdf.pages)

        # Return True if the fitting score is above the threshold
        return self.fitting_score(cv_text, job_description) > self.THRESHOLD
