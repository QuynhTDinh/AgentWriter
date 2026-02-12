# creator_agent.py
"""CreatorAgent - Layer 3: Creative Foundry.
Integrates BriefAgent, DraftAgent, and HumanizerAgent.
Processes insights into a polished, human-like Facebook post.
"""

import os
import json
from core import llm_client
from typing import Dict, Any, List

CREATOR_PROMPT_TEMPLATE = """
Bạn là một Giám đốc Sáng tạo (Creative Director) và Copywriter bậc thầy.
Nhiệm vụ của bạn là chọn ra insight tốt nhất và viết một bài post Facebook hoàn chỉnh, giàu cảm xúc và đậm chất cá nhân.

### 1. DỮ LIỆU ĐẦU VÀO:
#### Strategic Goal (CHỦ ĐỀ CHÍNH):
- Ideal: {{ideal}}
- Event: {{event}}

#### Insights & Research:
{{insights_data}}

#### Brand Context:
{{brand_data}}

#### DNA Văn phong (BẮT BUỘC TUÂN THỦ):
{{voice_dna}}

#### Yêu cầu Content:
- Framework: {{framework}}
- Format: {{format}}

{{evidence_requirements}}

---
### 2. QUY TRÌNH THỰC HIỆN (Suy nghĩ nội bộ):
- Bước 1: Chọn 1 insight "đắt" nhất từ danh sách để khai triển.
- Bước 2: Lên cấu trúc bài viết dựa trên Framework và Format yêu cầu.
  - **LƯU Ý QUAN TRỌNG VỀ ĐỊNH DẠNG "PHÂN TÍCH (ANALYTICAL)":**
    - Nếu Format là "Analytical" hoặc "Data-Driven":
    - BẮT BUỘC phải trích dẫn số liệu, dữ kiện cụ thể từ "Insights & Research" hoặc "Event".
    - Phải có phần "Bằng chứng/Số liệu" (Evidence) rõ ràng.
    - Phải phân tích sâu vào "Tại sao" (Why) và "Như thế nào" (How).
    - Tránh viết chung chung, cảm xúc sáo rỗng. Hãy viết như một chuyên gia phân tích sắc sảo.
- Bước 3: Viết bản thảo thô (Draft).
- Bước 4: Tinh chỉnh (Humanize) bản thảo bằng một bộ tiêu chuẩn khắt khe:
  * **Cấu trúc câu:** Phải rà soát để câu có đầy đủ Chủ ngữ - Vị ngữ. Tuyệt đối không để câu bị cụt lủn hoặc lửng lơ theo kiểu dịch thuật AI.
  * **Lọc ký tự:** Loại bỏ các dấu gạch ngang đầu dòng (-) hoặc các dấu ngoặc kép (") không cần thiết. Hãy dùng cách ngắt dòng hoặc dùng icon tinh tế thay thế để danh sách trông tự nhiên.
  * **Xưng hô (PRONOUNS):** Kiểm tra `pronoun_rules` trong Brand Context. 
    - Nếu là Brand tổ chức (như NMMG, Queen Gift): Tuyệt đối KHÔNG xưng 'mình'. Hãy dùng tên thương hiệu hoặc lối nói khách quan.
    - Nếu là Brand cá nhân (như Quỳnh Kute): Xưng 'mình' là hợp lệ.
    - Tuyệt đối phân biệt giữa "Giọng Brand" (chuyên nghiệp, đại diện tổ chức) và "Giọng Blogger độc lập" (quá thiên về cá nhân).
  * **Ngắt dòng:** Ngắt đoạn dựa trên nhịp điệu của câu chuyện. Mỗi đoạn không quá dài, nhưng cũng không ngắt vụn vặt làm nát mạch cảm xúc.
  * **Ngôn từ:** Sử dụng các 'Conversational patterns' từ DNA. Loại bỏ các sáo ngữ AI (AI-isms).

---
### 3. YÊU CẦU ĐẦU RA:
- Bài viết phải trôi chảy, tự nhiên như do lòng người viết ra, không có dấu vết của máy móc.
- Chỉ trả về nội dung bài viết Facebook hoàn chỉnh, không kèm theo bất kỳ lời dẫn giải hay ghi chú nào.
- Nếu là bài Analytical, hãy đảm bảo tính chính xác và thuyết phục của dữ liệu.

### TRẢ VỀ JSON:
{
  "chosen_insight_index": 0,
  "reasoning": "...",
  "final_post": "..."
}
"""

class CreatorAgent:
    def __init__(self):
        pass

    def create_content(self, insights_data: Dict[str, Any], brand_data: Dict[str, Any], voice_dna: Dict[str, Any] = None, pillars: List[Dict[str, Any]] = None, ideal: str = "", event: str = "", framework: str = "Tự do", content_format: str = "Bài post thông thường") -> Dict[str, Any]:
        """Processes insights into a polished Facebook post."""
        
        # Determine Voice DNA
        if not voice_dna or voice_dna == {}:
            voice_path = "data/personal_voice.json"
            if os.path.exists(voice_path):
                with open(voice_path, "r", encoding="utf-8") as f:
                    voice_dna = json.load(f)
        
        # Include pillars in brand context if provided
        combined_brand_data = brand_data.copy()
        if pillars:
            combined_brand_data["content_pillars"] = pillars

        criteria_path = "data/scoring_criteria.json"
        scoring_criteria = "{}"
        if os.path.exists(criteria_path):
            with open(criteria_path, "r", encoding="utf-8") as f:
                scoring_criteria = f.read()

        evidence_req = ""
        if "Analytical" in content_format or "Data" in content_format or "Phân tích" in content_format:
            evidence_req = """
#### YÊU CẦU ĐẶC BIỆT (EVIDENCE-BASED):
- Bài viết BẮT BUỘC phải phân tích hình ảnh và dữ liệu từ tài liệu đính kèm.
- Không được viết chung chung. Phải trích dẫn: "Theo báo cáo McKinsey...", "Như biểu đồ cho thấy...", "Số liệu chỉ ra rằng...".
- Cấu trúc bài viết cần có tính chính luận, thuyết phục cao.
"""

        prompt = CREATOR_PROMPT_TEMPLATE.replace("{{insights_data}}", json.dumps(insights_data, ensure_ascii=False, indent=2))
        prompt = prompt.replace("{{ideal}}", str(ideal))
        prompt = prompt.replace("{{event}}", str(event))
        prompt = prompt.replace("{{brand_data}}", json.dumps(combined_brand_data, ensure_ascii=False, indent=2))
        prompt = prompt.replace("{{voice_dna}}", json.dumps(voice_dna, ensure_ascii=False, indent=2))
        prompt = prompt.replace("{{framework}}", str(framework))
        prompt = prompt.replace("{{format}}", str(content_format))
        prompt = prompt.replace("{{evidence_requirements}}", evidence_req)
        prompt = prompt.replace("QUY TRÌNH THỰC HIỆN", f"TIÊU CHUẨN ĐẦU RA (Conan Viral Criteria):\n{scoring_criteria}\n\nQUY TRÌNH THỰC HIỆN")

        print("[CreatorAgent] Đang sáng tạo nội dung dựa trên bộ tiêu chí Viral...")
        raw = llm_client.call_text(prompt)
        
        try:
            import re
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            else:
                return {"final_post": raw.strip()}
        except:
            return {"final_post": raw.strip()}
