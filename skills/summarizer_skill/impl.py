import os
from typing import Dict, Any
from core.skill_base import BaseSkill
from core import llm_client

class SummarizerSkill(BaseSkill):
    """
    Summarizes content into key points and quotes.
    """
    def __init__(self):
        super().__init__(name="SummarizerSkill", description="Summarizes content.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            return "Summarize this."
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        file_contents = context.get("file_contents", [])
        
        # Merge content
        full_content = ""
        for item in file_contents:
            if item.get("type") == "text":
                full_content += f"\n{item.get('content')}\n"
        
        if not full_content:
             return {"content_summary": ""}

        # Load Prompt
        base_prompt = self._load_template("default")
        prompt = base_prompt.replace("{{content}}", full_content[:15000]) # Limit tokens
        
        summary = llm_client.call_text(prompt)
        
        print(f"[Summarizer] Content summarized.")
        return {"content_summary": summary}
