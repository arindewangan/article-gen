from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.agents.content_generator import ContentGeneratorAgent
from app.agents.seo_optimizer import SEOOptimizerAgent
from app.agents.design_agent import DesignAgent
from app.agents.blog_feeder import BlogFeederAgent

class SupervisorAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="Supervisor")
        self.content_agent = ContentGeneratorAgent()
        self.seo_agent = SEOOptimizerAgent()
        self.design_agent = DesignAgent()
        self.feeder_agent = BlogFeederAgent()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestrates the linear flow: Content -> SEO -> Design -> Publish
        """
        self.log("Starting workflow...")
        
        # 1. Generate Content
        state = self.content_agent.run(input_data)
        
        # 2. Optimize SEO
        state = self.seo_agent.run(state)
        
        # 3. Design/Format
        state = self.design_agent.run(state)
        
        # 4. Publish (if not draft_mode)
        if not input_data.get("draft_mode", False):
            state = self.feeder_agent.run(state)
        else:
            self.log("Skipping publish (Draft Mode)")
            state["publish_result"] = {"status": "draft", "message": "Saved as draft locally."}
            
        self.log("Workflow completed.")
        return state
