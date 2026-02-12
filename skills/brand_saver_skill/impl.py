from typing import Dict, Any
from core.skill_base import BaseSkill
from utils.brand_manager import BrandManager

class BrandSaverSkill(BaseSkill):
    """
    Saves the Brand Profile to disk.
    """
    def __init__(self):
        super().__init__(name="BrandSaverSkill", description="Saves Brand Profile json.")
        self.manager = BrandManager()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        profile = context.get("brand_profile", {})
        brand_name = context.get("brand_name_hint", "Unknown_Brand")
        
        # Override name if found in profile
        if "brand_name" in profile and profile["brand_name"]:
            brand_name = profile["brand_name"]
            
        if not profile:
            return {"status": "Failed to save: No profile data."}

        saved_path = self.manager.save_brand(brand_name, profile)
        print(f"[BrandSaver] Profile saved to: {saved_path}")
        
        return {"saved_path": saved_path, "final_post": f"Brand Profile saved to {saved_path}"}
