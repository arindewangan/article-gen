from typing import Dict
from app.core.profile_manager import ProfileManager
from app.agents.content_generator import ContentGeneratorAgent
from app.agents.seo_optimizer import SeoOptimizerAgent
from app.agents.design_agent import DesignAgent
from app.agents.blog_feeder import BlogFeederAgent
from app.agents.research_agent import ResearchAgent
from app.agents.image_generator_agent import ImageGeneratorAgent
from app.core.history_manager import HistoryManager

class Orchestrator:
    def __init__(self):
        self.profile_manager = ProfileManager()
        self.researcher = ResearchAgent()
        self.writer = ContentGeneratorAgent()
        self.seo = SeoOptimizerAgent()
        self.designer = DesignAgent()
        self.artist = ImageGeneratorAgent()
        self.publisher = BlogFeederAgent()
        self.history = HistoryManager()
    
    async def handle_request(self, profile_id: str, request_data: Dict) -> Dict:
        # 1. Fetch Profile
        profile = self.profile_manager.get_profile(profile_id)
        if not profile:
            return {"error": "Profile not found"}
            
        topic = request_data.get("topic")
        enable_search = request_data.get("enable_research", False)
        enable_image = request_data.get("enable_image", False)
        
        # 2. Prepare Context
        context = {
            "profile": profile,
            "topic": topic,
            "description": request_data.get("description"),
            "keywords": request_data.get("keywords", []),
            "category": request_data.get("category"),
            "tags": request_data.get("tags", []),
            "backlinks": request_data.get("backlinks", []),
            "instructions": request_data.get("instructions", ""),
            "draft_mode": request_data.get("draft", False),
            "research_data": "",
            "image_url": None
        }

        try:
            # 3. Research Phase
            if enable_search:
                print(f"[Orchestrator] Running Research for: {topic}")
                res_result = self.researcher.run(topic)
                context["research_data"] = res_result.get("research_report", "")
                if context["research_data"]:
                    context["instructions"] += f"\n\nIMPORTANT RESEARCH DATA TO USE:\n{context['research_data']}"

            # 4. Image Phase
            if enable_image:
                print(f"[Orchestrator] Generating Image for: {topic}")
                img_result = self.artist.run(topic)
                context["image_url"] = img_result.get("image_url")

            # 5. Writing Phase
            print("[Orchestrator] Generating Content...")
            draft_result = self.writer.run(topic, context)
            context["content"] = draft_result.get("content")

            # 6. SEO Phase
            print("[Orchestrator] Optimizing SEO...")
            seo_result = self.seo.run(context["content"], context)
            context["content"] = seo_result.get("optimized_content")
            context["seo_meta"] = seo_result.get("meta_tags")

            # 7. Design Phase
            print("[Orchestrator] Formatting HTML...")
            design_result = self.designer.run(context["content"], context)
            context["final_html"] = design_result.get("html")
            
            # Inject Image if exists
            if context["image_url"]:
                img_html = f'<div class="featured-image"><img src="{context["image_url"]}" alt="{topic}" style="width:100%; height:auto; border-radius:8px; margin-bottom:20px;"></div>'
                # Naive injection at top of body, or before first h1? 
                # Let's prepend to final_html
                context["final_html"] = img_html + context["final_html"]

            # 8. Publishing Phase
            publish_info = {}
            status = "Draft Ready"
            if not context["draft_mode"]:
                print("[Orchestrator] Publishing...")
                publish_info = await self.publisher.run(context["final_html"], context)
                status = "Published"
            else:
                 print("[Orchestrator] Draft Mode - Skipping Publish.")
                 publish_info = {"url": "Draft Mode - Not Published"}

            # 9. Log History
            self.history.add_entry(topic, profile.get("p_name"), status, publish_info.get("url"), {
                "keywords": context["keywords"],
                "image_generated": bool(context["image_url"]),
                "research_used": bool(context["research_data"])
            })

            return {
                "status": "completed",
                "publish_info": publish_info,
                "image_url": context["image_url"]
            }

        except Exception as e:
            print(f"[Orchestrator] Error: {e}")
            self.history.add_entry(topic, profile.get("p_name"), "Failed", None, {"error": str(e)})
            return {"error": str(e)}
