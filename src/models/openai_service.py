import json
import os

import openai
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

class OpenAIService:
    _instance = None
    _initialized = False
    MODEL = "gpt-4o"
    default_system_prompt = "You are a helpful assistant that helps users to select best buttons and textboxes on the page."
    def __new__(cls):
        """Create singleton instance."""
        if cls._instance is None:
            cls._instance = super(OpenAIService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize OpenAI client with API key only once."""
        if not self._initialized:
            openai.api_key = os.getenv("OPENAI_API_KEY")
            self.client = OpenAI(api_key=openai.api_key)
            OpenAIService._initialized = True

    def create_response(self, user_prompt, system_prompt=default_system_prompt, temperature=0.7):
        """Call OpenAI's LLM with the given prompts."""
        response = self.client.chat.completions.create(
            model=self.MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature
        )   
        return response.choices[0].message.content.strip()
    
    def create_response_with_tools(self, system_prompt, user_prompt, tools, tool_choice="auto", temperature=0.7):
        """Call OpenAI's LLM with tools."""
        response = self.client.chat.completions.create(
            model=self.MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            tools=tools,
            tool_choice=tool_choice,
            temperature=temperature
        )
        return json.loads(response.choices[0].message.tool_calls[0].function.arguments)
