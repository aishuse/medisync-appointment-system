# groq_client.py
import os
from dotenv import load_dotenv
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "groq-model-placeholder")

class GroqLLM:
    def __init__(self, api_key=None, model=None):
        self.api_key = api_key or GROQ_API_KEY
        self.model = model or GROQ_MODEL

    def predict(self, prompt: str) -> str:
        prompt_l = prompt.lower()
        if "fever" in prompt_l or "cough" in prompt_l:
            return "General Physician"
        if "rash" in prompt_l or "skin" in prompt_l:
            return "Dermatologist"
        if "ear" in prompt_l or "throat" in prompt_l:
            return "ENT Specialist"
        if "chest" in prompt_l or "heart" in prompt_l:
            return "Cardiologist"
        if "child" in prompt_l or "pediatric" in prompt_l:
            return "Pediatrician"
        return "General Physician"
