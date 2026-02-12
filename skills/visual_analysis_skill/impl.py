import os
from typing import Dict, Any, List
from core.skill_base import BaseSkill
from core import llm_client

class VisualAnalysisSkill(BaseSkill):
    """
    Skill to analyze images using Gemini Vision.
    Input: 'file_contents' from context.
    Output: Adds 'image_analysis' (text summary) to context.
    """
    def __init__(self):
        super().__init__(name="VisualAnalysisSkill", description="Analyzes images using AI Vision.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        """Loads a prompt template from file."""
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            return "Hãy mô tả chi tiết hình ảnh này."
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        file_contents = context.get("file_contents", [])
        image_analyses = []

        # Load Prompt
        base_prompt = self._load_template("default")

        for item in file_contents:
            if item.get("type") == "image":
                path = item.get("file_path", "unknown info")
                print(f"[VisualAnalysis] Analyzing image: {path}")
                
                img_data = {"mime_type": item["mime_type"], "data": item["content"]}
                
                try:
                    description = llm_client.call_gemini_vision(base_prompt, [img_data])
                    image_analyses.append(f"--- IMAGE ANALYSIS ({os.path.basename(path)}) ---\n{description}\n")
                except Exception as e:
                    print(f"[VisualAnalysis] Error analyzing {path}: {e}")
                    image_analyses.append(f"--- IMAGE ANALYSIS ERROR ({os.path.basename(path)}) ---\nCould not analyze image.\n")

        if not image_analyses:
            return {}

        # Merge with existing context string or create new key
        return {"image_analysis_text": "\n".join(image_analyses)}
