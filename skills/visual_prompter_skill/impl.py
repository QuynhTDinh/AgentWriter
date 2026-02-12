import os
from typing import Dict, Any
from core.skill_base import BaseSkill
from core import llm_client

class VisualPrompterSkill(BaseSkill):
    """
    Generates a visual concept description based on the final post content.
    """
    def __init__(self):
        super().__init__(name="VisualPrompterSkill", description="Generates visual concept for the post.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        """Loads a prompt template from file."""
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            path = os.path.join(self.template_dir, "default.txt")
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        final_post = context.get("final_post", "")
        plan = context.get("plan", {})
        
        if not final_post:
            return {"visual_concept": "Chưa có nội dung bài viết để tạo visual concept."}

        # Load Prompt
        base_prompt = self._load_template("default")

        # Fill Variables
        prompt = base_prompt.replace("{{final_post}}", final_post)
        prompt = prompt.replace("{{format}}", plan.get("format") or "General")
        
        visual_concept = llm_client.call_text(prompt)
        return {"visual_concept": visual_concept}
