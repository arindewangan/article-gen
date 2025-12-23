import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower() # ollama, openai, gemini
    
    # Ollama
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
    
    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
    
    # Gemini
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-pro-latest")
    
    # General
    DATA_DIR = os.path.join(os.getcwd(), "app", "data")
    PROFILES_PATH = os.path.join(DATA_DIR, "profiles.json")
    
    # Extensions
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
    IMAGE_PROVIDER = os.getenv("IMAGE_PROVIDER", "dalle-3") # dalle-3, stability
    STABILITY_API_KEY = os.getenv("STABILITY_API_KEY")


    @classmethod
    def get_llm_config(cls):
        return {
            "provider": cls.LLM_PROVIDER,
            "ollama_url": cls.OLLAMA_BASE_URL,
            "ollama_model": cls.OLLAMA_MODEL,
            "openai_key": cls.OPENAI_API_KEY,
            "openai_model": cls.OPENAI_MODEL,
            "gemini_key": cls.GEMINI_API_KEY,
            "gemini_model": cls.GEMINI_MODEL
        }
