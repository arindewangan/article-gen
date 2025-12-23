from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.core.profile_manager import ProfileManager, WebsiteProfile
from app.orchestrator import Orchestrator
import requests
from app.services.llm_factory import LLMFactory

router = APIRouter()
profile_manager = ProfileManager()
orchestrator = Orchestrator()

class CreatePostRequest(BaseModel):
    profile_id: str
    topic: str
    description: Optional[str] = ""
    keywords: List[str] = []
    category: Optional[str] = "Uncategorized"
    tags: List[str] = []
    backlinks: List[str] = []
    instructions: Optional[str] = ""
    draft: bool = False
    enable_research: bool = False
    enable_image: bool = False

class AnalyzeTemplateRequest(BaseModel):
    url: str

@router.post("/profiles", response_model=WebsiteProfile)
def create_profile(profile: WebsiteProfile):
    return profile_manager.create_profile(profile)

@router.delete("/profiles/{profile_id}")
def delete_profile(profile_id: str):
    success = profile_manager.delete_profile(profile_id)
    if not success:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"status": "success", "id": profile_id}

@router.get("/profiles", response_model=List[WebsiteProfile])
def list_profiles():
    return profile_manager.list_profiles()

@router.post("/verify-connection")
def verify_connection(profile: WebsiteProfile):
    from app.agents.blog_feeder import BlogFeederAgent
    agent = BlogFeederAgent()
    result = agent.verify_connection(profile)
    return result

@router.post("/analyze-template")
def analyze_template(req: AnalyzeTemplateRequest):
    try:
        res = requests.get(req.url, timeout=10)
        res.raise_for_status()
        html_content = res.text[:20000] 
        
        llm = LLMFactory.create_llm()
        system_prompt = "You are a specialized code converter."
        prompt = f"""
TASK: Convert the raw HTML into a template.
INSTRUCTIONS:
1. Retain <head>, styles, scripts, navbar, footer.
2. Replace the blog TITLE text with {{{{title}}}}.
3. Replace the blog BODY text with {{{{content}}}}.
4. OUTPUT RAW HTML ONLY. NO MARKDOWN. NO CONVERSATION.

EXAMPLE INPUT:
<html><body><nav>...</nav><h1>My First Post</h1><div class="content"><p>Hello world</p></div><footer>...</footer></body></html>

EXAMPLE OUTPUT:
<html><body><nav>...</nav><h1>{{{{title}}}}</h1><div class="content">{{{{content}}}}</div><footer>...</footer></body></html>

---
REAL INPUT CSS/HTML:
{html_content} 

REAL OUTPUT HTML:
"""
        raw_response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        template = raw_response
        
        if "```" in template:
            import re
            match = re.search(r'```(?:html)?\s*(.*?)\s*```', template, re.DOTALL | re.IGNORECASE)
            if match:
                 template = match.group(1)
        
        if "Based on" in template[:100] or "Here is" in template[:100]:
             idx = template.find("<")
             if idx != -1:
                 template = template[idx:]
        
        return {"status": "success", "template": template.strip()}

    except Exception as e:
         return {"status": "error", "message": str(e)}

@router.post("/posts")
async def create_post(request: CreatePostRequest):
    result = await orchestrator.handle_request(request.profile_id, request.dict())
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    return result

@router.get("/history")
def get_history():
    from app.core.history_manager import HistoryManager
    hm = HistoryManager()
    return hm.get_history()
