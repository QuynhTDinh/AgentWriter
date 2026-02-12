import os
import json
from typing import Dict, Optional

class BrandManager:
    """
    Manages loading and saving of Brand Profiles.
    """
    def __init__(self, brand_dir: str = "data/brands"):
        self.brand_dir = brand_dir
        if not os.path.exists(self.brand_dir):
            os.makedirs(self.brand_dir)

    def save_brand(self, brand_name: str, profile_data: Dict) -> str:
        """Saves a brand profile to JSON."""
        # Sanitize filename
        safe_name = "".join([c for c in brand_name if c.isalnum() or c in (' ', '-', '_')]).strip().replace(" ", "_").lower()
        file_path = os.path.join(self.brand_dir, f"{safe_name}.json")
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, ensure_ascii=False, indent=2)
        
        return file_path

    def load_brand(self, brand_name: str) -> Optional[Dict]:
        """Loads a brand profile by name (case-insensitive search)."""
        safe_name = "".join([c for c in brand_name if c.isalnum() or c in (' ', '-', '_')]).strip().replace(" ", "_").lower()
        file_path = os.path.join(self.brand_dir, f"{safe_name}.json")
        
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        
        # Fallback: Try exact match search in directory
        for filename in os.listdir(self.brand_dir):
            if filename.lower() == f"{safe_name}.json":
                with open(os.path.join(self.brand_dir, filename), "r", encoding="utf-8") as f:
                    return json.load(f)
                    
        return None

    def list_brands(self):
        """Returns a list of available brands."""
        return [f.replace(".json", "") for f in os.listdir(self.brand_dir) if f.endswith(".json")]
