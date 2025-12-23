from typing import Dict, Any
from app.agents.base_agent import BaseAgent

class ContentGeneratorAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="ContentGenerator")

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        topic = input_data.get("topic")
        keywords = input_data.get("keywords", [])
        description = input_data.get("description", "")
        backlinks = input_data.get("backlinks", [])
        instructions = input_data.get("instructions", "")
        
        system_prompt = (
            "You are an expert blog post writer. "
            "Write a comprehensive, engaging, and SEO-friendly blog post. "
            "Return ONLY the content in valid HTML format (using <h2>, <p>, <ul>, etc.), "
            "without the <html>, <head>, or <body> tags. Do not include markdown ticks."
        )
        
        prompt = (
            f"Topic: {topic}\n"
            f"Description/Summary: {description}\n"
            f"Keywords: {', '.join(keywords)}\n"
            f"Mandatory Backlinks to include naturally: {', '.join(backlinks)}\n"
            f"Additional Instructions: {instructions}\n"
            "\nWrite the blog post now."
        )


        self.log(f"Generating content for topic: {topic}")
        content = self.llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        return {
            **input_data,
            "generated_content": content
        }
