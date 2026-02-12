from core.skill_base import BaseSkill
from core.llm_client import llm_client
import json
import os

class FinalAuditSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="FinalAuditSkill")
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            print(f"[FinalAuditSkill] Warning: Template '{template_name}' not found. Using 'default'.")
            path = os.path.join(self.template_dir, "default.txt")
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context):
        print(f"--- [Skill] Running: {self.name} ---")
        
        post = context.get("final_post", "") or context.get("draft", "")
        brand_name = context.get("brand_name", "")
        brand_profile = context.get("brand_profile", {}) # Loaded from InputAudit
        
        # Determine Brand Constraints
        brand_dna = "Standard Professional"
        if brand_profile:
             brand_dna = json.dumps(brand_profile, ensure_ascii=False)

        if not post:
            return {"review_data": {"score": 0, "status": "NO_CONTENT"}}

        # Load Prompt
        template = self._load_template("default")
        prompt = template.replace("{{post}}", post)
        prompt = prompt.replace("{{brand_dna}}", brand_dna)
        
        response = llm_client.call_text(prompt)
        
        try:
            # Clean JSON
            cleaned = response.strip().replace("```json", "").replace("```", "")
            result = json.loads(cleaned)
            
            score = result.get("score", 0)
            status = result.get("status", "Review")
            safety = result.get("safety_check", "SAFE")
            critique = result.get("critique", "")
            
            print(f"🛡️ [FinalAudit] Score: {score}/10 | Status: {status} | Safety: {safety}")
            
            if safety != "SAFE":
                print(f"🚨 BRAND SAFETY VIOLATION: {result.get('safety_reason', 'Unknown')}")
                status = "REJECTED" # Override status
            
            # Populate review_data for dashboard compatibility
            review_data = {
                "score": score,
                "status": status,
                "critique": critique,
                "safety": safety
            }

            return {
                "review_data": review_data,
                "audit_score": score,
                "audit_status": status
            }
        except Exception as e:
            print(f"⚠️ [FinalAudit] JSON Error: {e}")
            return {"review_data": {"score": 0, "critique": response}}
