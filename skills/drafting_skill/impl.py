
import os
from typing import Dict, Any
from core.skill_base import BaseSkill
from core import llm_client

class DraftingSkill(BaseSkill):
    """
    Generates a raw draft based on insights and selected strategy.
    Loads prompts from 'templates/' directory.
    """
    def __init__(self):
        super().__init__(name="DraftingSkill", description="Generates raw content draft from templates.")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        """Loads a prompt template from file."""
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            print(f"[DraftingSkill] Warning: Template '{template_name}' not found. Using 'general'.")
            path = os.path.join(self.template_dir, "general.txt")
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        plan = context.get("plan", {})
        insights_data = context.get("insights_data", {}).get("insights", [])
        
        # Select best insight
        insight = insights_data[0] if insights_data else {"description": "Chưa có insight cụ thể"}
        
        # Determine Strategy & Template Key
        format_type = plan.get("format") or "General"
        template_key = "general"

        # Story Engine Logic: Check for story availability
        retrieved_story = context.get("retrieved_story", "")
        story_metadata = context.get("story_metadata", {})

        if retrieved_story:
            # STORY FOUND -> Use Storytelling Mode (Enhance the story)
            if "Analytical" not in format_type: # Only override if not strictly Analytical requested
                 template_key = "storytelling" 
                 print(f"[DraftingSkill] Story Found ('{story_metadata.get('title')}'). switching to Storytelling Mode.")
        else:
            # NO STORY FOUND -> Use Analytical Safe Mode (Prevent hallucination)
            # Unless user explicitly requested fiction/creative formats
            if "Fiction" not in format_type and "Creative" not in format_type and "Story" not in format_type:
                template_key = "analytical_safe_mode"
                print(f"[DraftingSkill] No Story Found. Switching to Analytical Safe Mode (Trust First).")

        # Specific user overrides (take precedence)
        if "Analytical" in format_type or "Phân tích" in format_type or "Data" in format_type:
            template_key = "analytical"
        elif "How-to" in format_type or "Hướng dẫn" in format_type:
            template_key = "tutorial"
        elif "Opinion" in format_type or "Quan điểm" in format_type:
            template_key = "opinion"
            
        print(f"[DraftingSkill] Final Strategy: {template_key}")

        # Load Prompt
        base_prompt = self._load_template(template_key)

        # Fill Variables
        # Story Engine Injection
        retrieved_story = context.get("retrieved_story", "")
        story_section = ""
        if retrieved_story:
            story_metadata = context.get("story_metadata", {})
            print(f"[DraftingSkill] Injecting Story: {story_metadata.get('title', 'Untitled')}")
            story_section = f"\nPERSONAL STORY TO INCLUDE:\n{retrieved_story}\n(Use this story to illustrate the point. Make it feel natural.)\n"
        
        prompt = base_prompt.replace("{{ideal}}", plan.get("ideal") or "")
        prompt = prompt.replace("{{event}}", plan.get("event") or "")
        prompt = prompt.replace("{{insight}}", str(insight))
        prompt = prompt.replace("{{framework}}", plan.get("framework") or "Free")
        prompt = prompt.replace("{{story}}", story_section) # Add placeholder to templates later
        
        # fallback if template doesn't have {{story}}
        if retrieved_story and "{{story}}" not in base_prompt:
             prompt += f"\n\nIMPORTANT: Weave this personal story into the content:\n{retrieved_story}"

        # Extra context for Analytical
        if "analytical" in template_key:
            full_context = context.get("full_context_text", "")
            # Truncate if too long
            prompt = prompt.replace("{{context_summary}}", full_context[:2000] + "...")
        
        draft = llm_client.call_text(prompt)
        return {"draft_content": draft}
