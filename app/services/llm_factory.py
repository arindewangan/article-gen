from typing import Dict, Any, Optional
import requests
from app.core.config import Config
# Import libs if needed, but we'll use Requests for Ollama/OpenAI REST to keep it lightweight or official SDKs if preferred.
# For simplicity and standard interface, we'll wrap them.

class LLMSBackend:
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        raise NotImplementedError

class OllamaBackend(LLMSBackend):
    def __init__(self):
        self.base_url = Config.OLLAMA_BASE_URL
        self.model = Config.OLLAMA_MODEL

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False
        }
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            return f"Error generating text with Ollama: {str(e)}"

class OpenAIBackend(LLMSBackend):
    def __init__(self):
        import openai
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
        self.model = Config.OPENAI_MODEL

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating text with OpenAI: {str(e)}"

class GeminiBackend(LLMSBackend):
    def __init__(self):
        import google.generativeai as genai
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        try:
            # Gemini doesn't have a strict 'system' role in 1.0, 1.5 supports it nicely.
            # We'll prepend system prompt for safety.
            full_prompt = f"System: {system_prompt}\nUser: {prompt}"
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            return f"Error generating text with Gemini: {str(e)}"

class LLMFactory:
    @staticmethod
    def create_llm() -> LLMSBackend:
        provider = Config.LLM_PROVIDER
        if provider == "openai":
            return OpenAIBackend()
        elif provider == "gemini":
            return GeminiBackend()
        else:
            return OllamaBackend()
