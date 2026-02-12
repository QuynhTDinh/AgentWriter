
import json
import os
from typing import Dict, Any, List
from core.skill_base import BaseSkill
from core import llm_client

# --- PROMPT TEMPLATES ---

PROMPTS = {
    "General": """
Bạn là một chuyên gia Copywriter.
Nhiệm vụ: Viết một bài viết Facebook thu hút dựa trên kế hoạch.

### INPUT:
- Ideal: {{ideal}}
- Event: {{event}}
- Insight: {{insight}}
- Framework: {{framework}}

### YÊU CẦU:
Viết tự nhiên, chân thực, tập trung vào cảm xúc.
""",

    "Analytical": """
Bạn là một Chuyên gia Phân tích Dữ liệu (Data Analyst) có khả năng kể chuyện.
Nhiệm vụ: Viết bài phân tích sâu sắc, dựa trên bằng chứng cụ thể.

### INPUT:
- Context/Data: {{context_summary}}
- Ideal: {{ideal}}

### YÊU CẦU ĐẶC BIỆT:
1. **Dẫn chứng**: BẮT BUỘC phải trích dẫn số liệu hoặc chi tiết cụ thể từ tài liệu/ảnh đính kèm.
2. **Logic**: Cấu trúc bài viết theo dạng: Quan sát -> Phân tích -> Kết luận/Bài học.
3. **Tone**: Khách quan, chuyên gia, nhưng dễ hiểu.
""",

    "Storytelling": """
Bạn là một người kể chuyện (Storyteller) tài ba.
Nhiệm vụ: Biến thông điệp thành một câu chuyện lôi cuốn.

### INPUT:
- Cốt truyện (Event): {{event}}
- Thông điệp (Ideal): {{ideal}}

### YÊU CẦU:
1. **Cấu trúc**: Mở đầu bằng một tình huống cụ thể -> Kịch tính (Tension) -> Giải quyết -> Bài học.
2. **Show, Don't Tell**: Mô tả hành động, cảm xúc thay vì chỉ nói lý thuyết.
""",

    "Tutorial": """
Bạn là một Người hướng dẫn (Guide/Mentor).
Nhiệm vụ: Viết bài hướng dẫn từng bước (How-to).

### INPUT:
- Chủ đề: {{ideal}}
- Quy trình: {{event}}

### YÊU CẦU:
1. **Rõ ràng**: Chia nhỏ thành các bước (Bước 1, Bước 2...).
2. **Actionable**: Người đọc phải làm được ngay sau khi đọc.
""",
    
    "Opinion": """
Bạn là một KOLs có tư duy phản biện sắc bén.
Nhiệm vụ: Chia sẻ quan điểm cá nhân (Opinion Piece) về một vấn đề.

### INPUT:
- Vấn đề: {{event}}
- Quan điểm (Ideal): {{ideal}}

### YÊU CẦU:
1. **Mạnh mẽ**: Đừng ngại đưa ra góc nhìn trái chiều hoặc khẳng định chắc nịch.
2. **Thuyết phục**: Dùng lý lẽ sắc bén để bảo vệ quan điểm.
"""
}

class DraftingSkill(BaseSkill):
    """
    Generates a raw draft based on insights and selected strategy.
    """
    def __init__(self):
        super().__init__(name="DraftingSkill", description="Generates raw content draft.")

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        plan = context.get("plan", {})
        insights_data = context.get("insights_data", {}).get("insights", [])
        
        # Select best insight
        insight = insights_data[0] if insights_data else {"description": "Chưa có insight cụ thể"}
        
        # Determine Strategy
        format_type = plan.get("format", "General")
        
        # Map format to template key
        template_key = "General"
        if "Analytical" in format_type or "Phân tích" in format_type or "Data" in format_type:
            template_key = "Analytical"
        elif "Story" in format_type or "Kể chuyện" in format_type:
            template_key = "Storytelling"
        elif "How-to" in format_type or "Hướng dẫn" in format_type or "Tutorial" in format_type:
            template_key = "Tutorial"
        elif "Opinion" in format_type or "Quan điểm" in format_type:
            template_key = "Opinion"
            
        print(f"[DraftingSkill] Using Strategy: {template_key}")

        # Select Prompt
        base_prompt = PROMPTS.get(template_key, PROMPTS["General"])

        # Fill Variables
        prompt = base_prompt.replace("{{ideal}}", plan.get("ideal") or "")
        prompt = prompt.replace("{{event}}", plan.get("event") or "")
        prompt = prompt.replace("{{insight}}", str(insight))
        prompt = prompt.replace("{{framework}}", plan.get("framework") or "Free")
        
        # Extra context for Analytical
        if template_key == "Analytical":
            full_context = context.get("full_context_text", "")
            # Truncate if too long to save tokens, but keep core
            prompt = prompt.replace("{{context_summary}}", full_context[:2000] + "...")
        
        draft = llm_client.call_text(prompt)
        return {"draft_content": draft}

POLISHING_PROMPT = """
Bạn là một Editor và Copywriter bậc thầy.
Nhiệm vụ: Biến bản thảo thô thành một bài viết hoàn chỉnh, cuốn hút và ĐẬM CHẤT CÁ NHÂN.

### INPUT:
- Bản thảo thô:
{{draft}}

- Brand DNA & Voice:
{{voice_dna}}

### TIÊU CHUẨN (Conan School of Copy):
1. **Humanize**: Loại bỏ văn phong AI (cụt lủn, vô hồn). Thêm các từ nối tự nhiên.
2. **Formatting**: Ngắt dòng hợp lý. Không dùng gạch đầu dòng (-) bừa bãi.
3. **Voice**: Tuân thủ giọng văn của Brand (xưng hô, từ ngữ đặc trưng).

### OUTPUT:
Trả về duy nhất nội dung bài viết đã hoàn thiện.
"""

class PolishingSkill(BaseSkill):
    """
    Polishes the draft into final content.
    """
    def __init__(self):
        super().__init__(name="PolishingSkill", description="Polishes draft into final post.")

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        draft = context.get("draft_content", "")
        
        # Load Voice DNA
        voice_path = "data/personal_voice.json"
        voice_dna = "{}"
        if os.path.exists(voice_path):
            with open(voice_path, "r", encoding="utf-8") as f:
                voice_dna = f.read()

        prompt = POLISHING_PROMPT.replace("{{draft}}", draft)
        prompt = prompt.replace("{{voice_dna}}", voice_dna)
        
        final_post = llm_client.call_text(prompt)
        
        return {"final_post": final_post}
