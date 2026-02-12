
import json
import os

history_path = "data/history.json"

if os.path.exists(history_path):
    with open(history_path, "r", encoding="utf-8") as f:
        history = json.load(f)
    
    # Patch recent entries
    for item in history:
        # TechFlow Verification
        if "iPhone 16" in item.get("final_post", "") or "TechFlow" in item.get("final_post", ""):
            item["brand"] = "TechFlow"
            item["brand_name"] = "TechFlow"
            
        # NMMG Verification
        elif "NMMG" in item.get("final_post", "") or "NgayMaiMacGi" in item.get("final_post", ""):
            item["brand"] = "NMMG"
            item["brand_name"] = "NMMG"
            
        # Queen Verification
        elif "queen" in item.get("final_post", "").lower():
            item["brand"] = "Queen"
            item["brand_name"] = "Queen"
            
        # Quynh Kute Verification
        elif "Quỳnh Kute" in item.get("final_post", "") or "quynhkute" in item.get("final_post", "").lower():
            item["brand"] = "Quỳnh Kute"
            item["brand_name"] = "Quỳnh Kute"

        # Onboarding Logs (Set a system brand)
        elif "Brand Profile saved" in item.get("final_post", ""):
            item["brand"] = "System"
            item["brand_name"] = "System Log"

        # Ensure default
        if "brand" not in item:
             item["brand"] = "Personal"
             item["brand_name"] = "Personal"

    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
    print("History patched successfully.")
