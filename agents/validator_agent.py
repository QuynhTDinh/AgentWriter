# validator_agent.py
"""ValidatorAgent - Layer 4: Quality Assurance & Visuals.
Integrates ReviewAgent (Editorial Board) and ArtistAgent.
Ensures quality and generates visual prompts.
"""

import os
import json
import re
from typing import Dict, Any
from core import llm_client

VALIDATOR_PROMPT_TEMPLATE = """
Bạn là một Hội đồng biên tập (Editorial Board) và Giám đốc Nghệ thuật (Art Director).
Hãy đánh giá bài viết dưới đây và đề xuất hình ảnh minh họa.

### 1. DỮ LIỆU ĐẦU VÀO:
#### Bài viết:
---
{{draft_text}}
---

#### Brief & Insight:
{{brief_json}}

#### DNA Văn phong:
{{voice_dna}}

---
### 2. NHIỆM VỤ CỦA HỘI ĐỒNG BIÊN TẬP:
Hãy đánh giá bài viết qua 3 góc nhìn:
- **Tâm lý khách hàng**: Đã chạm đúng Tension/Motivation chưa?
- **Tối ưu chuyển đổi**: Hook có mạnh không? CTA có rõ ràng không?
- **DNA cá nhân & Xưng hô**: Có nghe đúng giọng của tác giả/thương hiệu không? Đặc biệt kiểm tra cách xưng hô có vi phạm `pronoun_rules` không (ví dụ: Brand đại diện công ty có xưng 'mình' sai quy định không?)

### 3. NHIỆM VỤ CỦA GIÁM ĐỐC NGHỆ THUẬT:
- Đề xuất 1 Concept hình ảnh (Visual Prompt) để đi kèm bài viết này (Midjourney/DALL-E style).

---
### TRẢ ВỀ ĐỊNH DẠNG JSON DUY NHẤT:
{
  "score": (điểm 1-10),
  "approved": (true nếu score >= 8.5),
  "feedback": "...",
  "visual_prompt": "...",
  "visual_concept_vn": "..."
}
"""

class ValidatorAgent:
    def __init__(self):
        pass

    def validate_and_visualize(self, draft_text: str, brief_data: Dict[str, Any], brand_identity: Dict[str, Any] = None, voice_dna: Dict[str, Any] = None) -> Dict[str, Any]:
        """Reviews content and generates visual prompts."""
        
        # Load fallbacks if not provided
        if not voice_dna:
            voice_path = "data/personal_voice.json"
            if os.path.exists(voice_path):
                with open(voice_path, "r", encoding="utf-8") as f:
                    voice_dna = json.load(f)
            else:
                voice_dna = {}

        criteria_path = "data/scoring_criteria.json"
        scoring_criteria = "{}"
        if os.path.exists(criteria_path):
            with open(criteria_path, "r", encoding="utf-8") as f:
                scoring_criteria = f.read()

        prompt = VALIDATOR_PROMPT_TEMPLATE.replace("{{draft_text}}", draft_text)
        prompt = prompt.replace("{{brief_json}}", json.dumps(brief_data, ensure_ascii=False, indent=2))
        prompt = prompt.replace("{{voice_dna}}", json.dumps(voice_dna, ensure_ascii=False, indent=2))
        
        # If we have identity, inject it into the brief for validation context
        if brand_identity:
            prompt = prompt.replace("#### Brief & Insight:", f"#### Brand Identity:\n{json.dumps(brand_identity, ensure_ascii=False, indent=2)}\n\n#### Brief & Insight:")

        prompt = prompt.replace("NHIỆM VỤ CỦA HỘI ĐỒNG BIÊN TẬP:", f"TIÊU CHÍ CHẤM ĐIỂM (Conan Viral Criteria):\n{scoring_criteria}\n\nNHIỆM VỤ CỦA HỘI ĐỒNG BIÊN TẬP:")

        print("[ValidatorAgent] Hội đồng biên tập đang kiểm duyệt bài viết dựa trên tiêu chuẩn Conan School...")
        raw = llm_client.call_text(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            return json.loads(json_match.group(0)) if json_match else {}
        except:
            return {"score": 0, "approved": False, "feedback": "Lỗi parse JSON"}
