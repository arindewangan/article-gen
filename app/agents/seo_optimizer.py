from typing import Dict, Any
from app.agents.base_agent import BaseAgent

class SeoOptimizerAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="SEOOptimizer")

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        content = input_data.get("generated_content", "")
        topic = input_data.get("topic", "")
        
        system_prompt = (
            "You are an SEO expert. Analyze the given blog post content. "
            "Generate an optimized Title, a Slug, and a Meta Description. "
            "Return the result in JSON format: {\"title\": \"...\", \"slug\": \"...\", \"meta_description\": \"...\"}"
        )
        
        prompt = f"Topic: {topic}\nContent Preview: {content[:1000]}..."
        
        self.log("Optimizing SEO metadata...")
        seo_data_str = self.llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        import json
        try:
            # Flexible JSON parsing if LLM adds ticks
            clean_json = seo_data_str.replace("```json", "").replace("```", "").strip()
            seo_data = json.loads(clean_json)
        except json.JSONDecodeError:
            self.log("Failed to parse JSON from SEO agent. Using fallback.")
            seo_data = {
                "title": topic,
                "slug": topic.lower().replace(" ", "-"),
                "meta_description": f"Read about {topic}."
            }

        return {
            **input_data,
            "seo_metadata": seo_data
        }
