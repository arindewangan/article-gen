from typing import Any, Dict
from app.services.llm_factory import LLMFactory
from app.core.config import Config

class BaseAgent:
    def __init__(self, name: str, instructions: str = "", response_format: str = "text"):
        self.name = name
        self.instructions = instructions
        self.response_format = response_format
        self.llm = LLMFactory.create_llm()
        self.config = Config

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main execution method for the agent.
        Must be implemented by subclasses.
        """
        raise NotImplementedError

    def log(self, message: str):
        print(f"[{self.name}] {message}")
