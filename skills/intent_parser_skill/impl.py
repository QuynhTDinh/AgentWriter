import json
import re
import os
from typing import Dict, Any
from core.skill_base import BaseSkill
from core import llm_client

class IntentParserSkill(BaseSkill):
    """
    Parses user prompt and context into structured intent data.
    """
    def __init__(self):
        super().__init__(name="IntentParserSkill", description="Extracts intent from prompt and files.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        """Loads a prompt template from file."""
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            return "Please parse this prompt."
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_prompt = context.get("user_prompt", "")
        file_contents = context.get("file_contents", [])
        image_analysis = context.get("image_analysis_text", "")
        
        # Merge file context
        full_context = ""
        for item in file_contents:
            if item.get("type") == "text":
                full_context += f"\n--- DOC ({item.get('file_path')}) ---\n{item.get('content')}\n"
        
        full_context += f"\n{image_analysis}"

        # Load Prompt
        base_prompt = self._load_template("default")

        prompt = base_prompt.replace("{{prompt}}", user_prompt)
        prompt = prompt.replace("{{context}}", full_context)
        
        raw = llm_client.call_text(prompt)
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            parsed = json.loads(json_match.group(0)) if json_match else {}
            
            # Merge with existing plan (CLI args take precedence)
            existing_plan = context.get("plan", {})
            
            # Update parsed with existing values if they are non-empty
            for k, v in existing_plan.items():
                if v: 
                    parsed[k] = v
            
            # Return parsed data merged into a 'plan' key
            return {
                "plan": parsed,
                "full_context_text": full_context 
            }
        except Exception as e:
            print(f"[IntentParser] Failed to parse JSON: {e}")
            return {"plan": {}}
