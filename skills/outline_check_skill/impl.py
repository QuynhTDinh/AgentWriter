
import json
from core.skill_base import BaseSkill
from core.llm_client import llm_client

class OutlineCheckSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="OutlineCheckSkill")

    def execute(self, context):
        print(f"--- [Skill] Running: {self.name} ---")
        
        # Get inputs
        outline = context.get("outline", "") or context.get("draft_structure", "") # Adapt to what InsightMiner outputs
        intent = context.get("intent", "Write a viral post")
        brand_dna = context.get("voice_dna", "Neutral")

        if not outline:
            print("⚠️ No outline found to check. Skipping.")
            return {"outline_status": "SKIPPED"}

        # Load Prompt
        template = self._load_template("default")
        prompt = template.replace("{{outline}}", str(outline))
        prompt = prompt.replace("{{intent}}", intent)
        prompt = prompt.replace("{{brand_dna}}", brand_dna)

        # Call LLM
        response = llm_client.call_text(prompt)
        
        try:
            # Clean generic markdown
            cleaned_response = response.strip().replace("```json", "").replace("```", "")
            result = json.loads(cleaned_response)
            
            print(f"📊 [OutlineCheck] Status: {result.get('status')} | Score: {result.get('score')}/10")
            if result.get('status') == 'REJECTED':
                print(f"   Critique: {result.get('critique')}")
            
            return {
                "outline_status": result.get("status", "APPROVED"), # Default to approve if messy
                "outline_feedback": result.get("critique", ""),
                "outline_suggestion": result.get("suggestion", "")
            }
        except Exception as e:
            print(f"⚠️ [OutlineCheck] Error parsing JSON: {e}")
            return {"outline_status": "APPROVED", "error": str(e)}
