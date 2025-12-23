import requests
import json
from app.core.config import Config
from app.agents.base_agent import BaseAgent

class ResearchAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Research Agent",
            instructions="You are a researcher. Your goal is to find accurate facts and data about the given topic.",
            response_format="json_object"
        )
        self.api_key = Config.TAVILY_API_KEY

    def research_topic(self, topic: str) -> str:
        """
        Searches the web for the topic and returns a summarized list of facts.
        """
        if not self.api_key:
            return "Research Skipped: No TAVILY_API_KEY found in configuration."

        print(f"[{self.name}] Searching for: {topic}")
        
        try:
            # Simple Tavily Search API call
            url = "https://api.tavily.com/search"
            payload = {
                "api_key": self.api_key,
                "query": topic,
                "search_depth": "basic",
                "include_answer": True,
                "max_results": 3
            }
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Format results
            context_str = "## Research Data (Facts & Sources)\n\n"
            
            if data.get("answer"):
                 context_str += f"**Quick Answer**: {data.get('answer')}\n\n"
            
            for result in data.get("results", []):
                context_str += f"- **{result.get('title')}**: {result.get('content')}\n"
                context_str += f"  *Source*: {result.get('url')}\n\n"
                
            return context_str

        except Exception as e:
            print(f"[{self.name}] Search failed: {e}")
            return f"Research Error: Could not fetch data. {str(e)}"

    def run(self, topic: str) -> dict:
        # For the Research Agent, 'run' triggers the search
        report = self.research_topic(topic)
        return {"research_report": report}
