import json
import re
import os
from typing import Dict, Any
from core.skill_base import BaseSkill
from core import llm_client

class BrandAnalyzerSkill(BaseSkill):
    """
    Analyzes content to extract a Brand Profile.
    """
    def __init__(self):
        super().__init__(name="BrandAnalyzerSkill", description="Extracts Brand Voice & Profile.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            return "Analyze this brand."
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        file_contents = context.get("file_contents", [])
        brand_name_hint = context.get("brand_name_hint", "Unknown Brand")
        
        # Merge content
        full_content = ""
        for item in file_contents:
            if item.get("type") == "text":
                full_content += f"\n--- SOURCE ({item.get('file_path')}) ---\n{item.get('content')}\n"
        
        if not full_content:
             return {"brand_profile": {}}

        # Load Prompt
        base_prompt = self._load_template("default")

        # Fill Variables
        prompt = base_prompt.replace("{{content}}", full_content[:10000]) # Limit tokens
        prompt = prompt.replace("{{brand_name_hint}}", brand_name_hint)
        
        raw = llm_client.call_text(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            profile = json.loads(json_match.group(0)) if json_match else {}
            return {"brand_profile": profile}
        except Exception as e:
            print(f"[BrandAnalyzer] Failed to parse JSON: {e}")
            return {"brand_profile": {}}
