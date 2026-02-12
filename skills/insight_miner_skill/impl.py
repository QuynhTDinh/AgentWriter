import json
import re
import os
from typing import Dict, Any
from core.skill_base import BaseSkill, SkillError
from core import llm_client

class InsightMinerSkill(BaseSkill):
    """
    Mines insights from the plan and context.
    """
    def __init__(self):
        super().__init__(name="InsightMinerSkill", description="Mines deep insights from context.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def validate_input(self, context: Dict[str, Any]) -> bool:
        if "plan" not in context:
            raise SkillError("Missing 'plan' in context. Run IntentParserSkill first.")
        return True

    def _load_template(self, template_name: str) -> str:
        """Loads a prompt template from file."""
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            return "Please find insights."
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        plan = context.get("plan", {})
        ideal = plan.get("ideal", "")
        event = plan.get("event", "")
        full_context = context.get("full_context_text", "")
        
        # Load Prompt
        base_prompt = self._load_template("default")
        
        prompt = base_prompt.replace("{{ideal}}", str(ideal))
        prompt = prompt.replace("{{event}}", str(event))
        prompt = prompt.replace("{{context}}", str(full_context))
        
        raw = llm_client.call_text(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            insights = json.loads(json_match.group(0)) if json_match else {}
            return {"insights_data": insights}
        except Exception as e:
            print(f"[InsightMiner] Failed to parse JSON: {e}")
            return {"insights_data": {}}
