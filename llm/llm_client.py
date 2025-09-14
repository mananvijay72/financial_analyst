from google import genai
from google.genai import types
from dotenv import load_dotenv
import os

load_dotenv()
gemini_api_key = os.getenv('gemini_api_key')

class LLMClient:
    
    def __init__(self):
        self.client = genai.Client(api_key = gemini_api_key)


    def generate_content(self, model: str, contents, config):
        response = self.client.models.generate_content(
            model=model,
            contents=contents,
            config=config,
        )
        return response