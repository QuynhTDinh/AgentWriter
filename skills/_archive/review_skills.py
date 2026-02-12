
import json
import os
from typing import Dict, Any, List
from core.skill_base import BaseSkill
from core import llm_client

CRITIQUE_PROMPT = """
Bạn là một Hội đồng biên tập (Editorial Board) khó tính.
Nhiệm vụ: Đánh giá bài viết sau dựa trên tiêu chuẩn Viral.

### BÀI VIẾT:
{{post}}

### TIÊU CHÍ ĐÁNH GIÁ (Thang điểm 1-10):
1. **Độ hấp dẫn (Hook):** 3 giây đầu có giữ chân được độc giả không?
2. **Giá trị (Value):** Bài viết có mang lại insight hay cảm xúc gì không?
3. **Tính lan truyền (Shareability):** Người đọc có muốn chia sẻ không?
4. **Giọng văn (Voice):** Có đúng chất của Brand/Tác giả không?

### OUTPUT JSON:
{
  "score": 8.5,
  "critique": "Nhận xét chi tiết...",
  "status": "APPROVED" | "REJECTED"
}
"""

class CritiqueSkill(BaseSkill):
    """
    Critiques the final post and assigns a score.
    """
    def __init__(self):
        super().__init__(name="CritiqueSkill", description="Scores and critiques content.")

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        post = context.get("final_post", "")
        
        prompt = CRITIQUE_PROMPT.replace("{{post}}", post)
        raw = llm_client.call_text(prompt)
        
        try:
            import re
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            result = json.loads(json_match.group(0)) if json_match else {}
            return {"review_data": result}
        except:
            return {"review_data": {"score": 0, "status": "ERROR"}}
