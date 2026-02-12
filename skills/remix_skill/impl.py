import json
import re
import os
from typing import Dict, Any
from core.skill_base import BaseSkill
from core import llm_client

class RemixSkill(BaseSkill):
    """
    Remixes content into multiple formats.
    """
    def __init__(self):
        super().__init__(name="RemixSkill", description="Remixes content for Social Media.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            return "Remix this."
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        summary = context.get("content_summary", "")
        
        if not summary:
             return {"remixed_content": {}}

        # Load Prompt
        base_prompt = self._load_template("default")
        prompt = base_prompt.replace("{{summary}}", summary)
        
        raw = llm_client.call_text(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            remixed = json.loads(json_match.group(0)) if json_match else {}
            return {"remixed_content": remixed}
        except Exception as e:
            print(f"[RemixSkill] Failed to parse JSON: {e}")
            return {"remixed_content": {}}
