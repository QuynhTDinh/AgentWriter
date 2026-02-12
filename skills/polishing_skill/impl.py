import os
import json
from typing import Dict, Any
from core.skill_base import BaseSkill
from core import llm_client

class PolishingSkill(BaseSkill):
    """
    Polishes the draft into final content.
    """
    def __init__(self):
        super().__init__(name="PolishingSkill", description="Polishes draft into final post.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")
        from utils.brand_manager import BrandManager
        self.brand_manager = BrandManager()

    def _load_template(self, template_name: str) -> str:
        """Loads a prompt template from file."""
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            return "Please polish this text."
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        draft = context.get("draft_content", "")
        plan = context.get("plan", {})
        brand_name = plan.get("brand") # Get brand from plan
        
        voice_dna = "Default Voice: Neutral, Professional."
        
        # 1. Try loading specific Brand Profile
        if brand_name:
            print(f"[PolishingSkill] Loading Brand Profile for: '{brand_name}'")
            profile = self.brand_manager.load_brand(brand_name)
            if profile:
                # Format profile into string for LLM
                voice_dna = json.dumps(profile, ensure_ascii=False, indent=2)
            else:
                print(f"[PolishingSkill] Warning: Brand '{brand_name}' not found. Falling back to default.")
        
        # 2. Fallback to Personal Voice if no brand specified
        if not brand_name or voice_dna == "Default Voice: Neutral, Professional.":
             voice_path = "data/personal_voice.json"
             if os.path.exists(voice_path):
                 print(f"[PolishingSkill] Using Personal Voice (legacy).")
                 with open(voice_path, "r", encoding="utf-8") as f:
                     voice_dna = f.read()

        # Load Prompt
        base_prompt = self._load_template("default")

        prompt = base_prompt.replace("{{draft}}", draft)
        prompt = prompt.replace("{{voice_dna}}", voice_dna)
        
        final_post = llm_client.call_text(prompt)
        
        return {"final_post": final_post}
