import requests
import os
from app.core.config import Config
from app.agents.base_agent import BaseAgent

class ImageGeneratorAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Image Generator Agent",
            instructions="Generate a featured image for the blog post.",
            response_format="json_object"
        )
        self.provider = Config.IMAGE_PROVIDER
        self.openai_key = Config.OPENAI_API_KEY
        self.stability_key = Config.STABILITY_API_KEY

    def generate_image(self, prompt: str) -> str:
        """
        Generates an image and returns the URL (or saves it locally and returns path).
        Returns None if generation fails.
        """
        if self.provider == "dalle-3":
            return self._generate_dalle3(prompt)
        elif self.provider == "stability":
            return self._generate_stability(prompt)
        else:
            print(f"[{self.name}] Unknown provider: {self.provider}")
            return None

    def _generate_dalle3(self, prompt: str) -> str:
        if not self.openai_key:
            print(f"[{self.name}] Skipped: No OPENAI_API_KEY.")
            return None
        
        print(f"[{self.name}] Generating with DALL-E 3: {prompt[:50]}...")
        
        try:
            url = "https://api.openai.com/v1/images/generations"
            headers = {
                "Authorization": f"Bearer {self.openai_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "dall-e-3",
                "prompt": prompt,
                "n": 1,
                "size": "1024x1024"
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            data = response.json()
            
            image_url = data['data'][0]['url']
            return image_url # DALL-E 3 returns a short-lived URL
            
        except Exception as e:
            print(f"[{self.name}] DALL-E 3 Error: {e}")
            return None

    def _generate_stability(self, prompt: str) -> str:
        if not self.stability_key:
            print(f"[{self.name}] Skipped: No STABILITY_API_KEY.")
            return None

        print(f"[{self.name}] Generating with Stability AI: {prompt[:50]}...")
        # Stability API logic (simplified)
        # For simplicity in this demo, we'll focus on DALL-E 3 primarily, 
        # but this is where you'd add the Stability request.
        return None

    def run(self, topic: str) -> dict:
        # Generate an image prompt based on the topic (simple logic for now)
        image_prompt = f"A high-quality, modern featured image for a blog post about: {topic}. Minimalist, professional style."
        
        image_url = self.generate_image(image_prompt)
        
        return {"image_url": image_url}
