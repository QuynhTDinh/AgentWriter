
import os
import json
from core.skill_base import BaseSkill
from utils.brand_manager import BrandManager

class InputAuditSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="InputAuditSkill")
        self.brand_manager = BrandManager()

    def execute(self, context):
        print(f"--- [Skill] Running: {self.name} ---")
        
        prompt = context.get("user_prompt", "") or context.get("initial_prompt", "") or context.get("prompt", "")
        # Fallback if orchestrator puts it elsewhere
        if not prompt and "args" in context:
             prompt = context["args"].get("prompt", "")

        files = context.get("files", [])
        brand_name = context.get("brand_name_hint", "")
        
        errors = []
        warnings = []
        
        # 1. Prompt Audit
        if not prompt:
            errors.append("❌ Missing Prompt: No instruction provided.")
        elif len(prompt.strip()) < 5:
            warnings.append("⚠️ Weak Prompt: Instruction is too short (< 5 chars). AI might hallucinate.")
            
        # 2. File Audit
        if files:
            for f in files:
                if not os.path.exists(f):
                    errors.append(f"❌ File Not Found: {f}")
                elif os.path.getsize(f) == 0:
                    warnings.append(f"⚠️ Empty File: {f}")
        
        # 3. Brand Audit
        profile = None
        if brand_name:
            profile = self.brand_manager.load_brand(brand_name)
            if not profile:
                 warnings.append(f"⚠️ Brand Not Found: '{brand_name}'. Will use default/personal voice.")
            else:
                 print(f"✅ [InputAudit] Brand '{brand_name}' verified.")
        
        # Construct Result
        if errors:
            status = "FAILED"
            feedback = "\n".join(errors + warnings)
            print(f"🛑 [InputAudit] BLOCKING ERRORS FOUND:\n{feedback}")
            # In a real agentic loop, we might ask for clarification. 
            # For now, we print and let the workflow decide (or crash).
        else:
            status = "PASSED"
            feedback = "\n".join(warnings) if warnings else "All inputs look good."
            print(f"✅ [InputAudit] Inputs Validated. {feedback}")

        return {
            "audit_status": status,
            "audit_feedback": feedback,
            "brand_profile": profile
        }
