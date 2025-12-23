from typing import Dict, Any
from app.agents.base_agent import BaseAgent

class DesignAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="DesignAgent")

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        content = input_data.get("generated_content", "")
        seo_metadata = input_data.get("seo_metadata", {})
        
        # In a real scenario, this would inject specific CSS classes based on the profile
        # For now, we wrap it in a clean article structure
        
        title = seo_metadata.get("title", "Blog Post")
        
        final_html = f"""
        <article class="blog-post">
            <header>
                <h1>{title}</h1>
            </header>
            <div class="content">
                {content}
            </div>
        </article>
        """
        
        self.log("Formatted HTML content.")
        
        return {
            **input_data,
            "final_html": final_html
        }
