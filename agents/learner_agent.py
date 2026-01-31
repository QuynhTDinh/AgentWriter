# learner_agent.py
import os
import json
from core import llm_client
from typing import List, Dict, Any

LEARNER_PROMPT_TEMPLATE = """
Bạn là một chuyên gia ngôn ngữ học và chuyên gia phân tích văn phong (Personal Brand Voice Strategist).
Dưới đây là các bài viết mẫu của người dùng. Hãy phân tích DNA văn phong của họ một cách chi tiết để chúng ta có thể bắt chước chính xác trong tương lai.

### Các bài viết mẫu:
{{samples}}

### Yêu cầu phân tích:
Hãy trả về một file cấu trúc JSON duy nhất với các trường sau:

1. **writing_rhythm**: Nhịp điệu câu (Câu dài hay ngắn? Cách ngắt dòng có đặc biệt không? Có hay dùng cấu trúc song hành không?)
2. **vocabulary_preferences**: Các từ vựng hay dùng, cách xưng hô (mình, bạn, khách...), các thuật ngữ tiếng Anh hay dùng kèm.
3. **emoji_fingerprint**: Cách sử dụng emoji (Mật độ cao hay thấp? Các emoji đặc trưng là gì?).
4. **formatting_style**: Cách trình bày bài viết (Tiêu đề, bullet points, khoảng trắng, cách dẫn dắt).
5. **archetype_and_tone**: Hình mẫu nhân vật và tông giọng (Ví dụ: Người dẫn đường thông thái, chân thành, quyết đoán...).
6. **emotional_triggers_and_vulnerability**: Cách tác giả thể hiện cảm xúc, sự thú nhận lỗi sai, hoặc những trăn trở cá nhân để tạo sự kết nối người-với-người.
7. **conversational_patterns**: Những từ ngữ mang tính khẩu ngữ, cách đặt câu hỏi tu từ, hoặc cách bắt đầu câu chuyện như đang nói chuyện trực tiếp (ví dụ: "Thú thật...", "Nói đến đây mình mới nhớ...", "Có bao giờ bạn...").
8. **structural_patterns**: Cách mở bài và kết bài đặc trưng. Các bước triển khai nội dung thường thấy.
9. **unique_quirks**: Những điểm đặc biệt khác không lẫn vào đâu được.

### Trả về định dạng JSON:
{
  "writing_rhythm": "...",
  "vocabulary_preferences": ["..."],
  "emoji_fingerprint": "...",
  "formatting_style": "...",
  "archetype_and_tone": "...",
  "emotional_triggers": "...",
  "conversational_patterns": ["..."],
  "structural_patterns": "...",
  "unique_quirks": ["..."]
}
"""

class LearnerAgent:
    def __init__(self, samples_dir: str = "data/samples"):
        self.samples_dir = samples_dir

    def load_samples(self) -> str:
        all_content = ""
        for filename in os.listdir(self.samples_dir):
            if filename.endswith(".txt"):
                with open(os.path.join(self.samples_dir, filename), "r", encoding="utf-8") as f:
                    all_content += f"\n--- BÀI MẪU: {filename} ---\n"
                    all_content += f.read() + "\n"
        return all_content

    def learn_style(self) -> Dict[str, Any]:
        print("[LearnerAgent] Đang đọc các bài mẫu...")
        samples_text = self.load_samples()
        if not samples_text:
            return {"error": "Không tìm thấy bài mẫu nào trong thư mục data/samples/"}

        print("[LearnerAgent] Đang phân tích DNA văn phong bằng AI...")
        prompt = LEARNER_PROMPT_TEMPLATE.replace("{{samples}}", samples_text)
        
        raw_response = llm_client.call_text(prompt)
        
        try:
            # Clean JSON response
            import re
            json_match = re.search(r'\{.*\}', raw_response, re.DOTALL)
            if json_match:
                clean_json = json_match.group(0)
                analysis = json.loads(clean_json)
                
                # Lưu vào file personal_voice.json
                with open("data/personal_voice.json", "w", encoding="utf-8") as f:
                    json.dump(analysis, f, ensure_ascii=False, indent=2)
                
                return analysis
            else:
                raise ValueError("Không tìm thấy JSON trong phản hồi của AI")
        except Exception as e:
            print(f"[LearnerAgent] Lỗi khi parse JSON: {e}")
            return {"error": str(e), "raw": raw_response}

if __name__ == "__main__":
    learner = LearnerAgent()
    result = learner.learn_style()
    print("\n--- KẾT QUẢ PHÂN TÍCH DNA VĂN PHONG ---")
    print(json.dumps(result, ensure_ascii=False, indent=2))
