
import os
import json
import llm_client

ideal = "Xây dựng thương hiệu cá nhân bền vững"
event = "Chia sẻ về hành trình 10 năm làm nghề"

RESEARCH_PROMPT_TEMPLATE = """
Bạn là một chuyên gia nghiên cứu thị trường và tâm lý xã hội.
Dựa trên mục tiêu (Ideal) và bối cảnh (Event) dưới đây, hãy thực hiện một nghiên cứu nhanh về chủ đề này.

### Yêu cầu:
- Ideal: {{ideal}}
- Event: {{event}}

### Hãy cung cấp các thông tin sau (Yêu cầu trích dẫn nguồn rõ ràng):
1. **Market Context**: Hiện tại cộng đồng (LinkedIn, Substack, Facebook) đang nói gì về vấn đề này? Kèm theo nguồn hoặc tên trào lưu nếu có.
2. **Common Myths**: Những quan niệm sai lầm phổ biến hiện nay.
3. **Expert Perspectives & Theories**: Các học thuyết, mô hình (ví dụ: mô hình tâm lý Y, học thuyết X) hoặc góc nhìn từ các chuyên gia cụ thể.
4. **Factual Hooks & Data**: Các con số, dữ liệu nghiên cứu hoặc câu nói nổi tiếng (ghi rõ tác giả).

### Trả về định dạng JSON duy nhất:
{
  "market_context": "...",
  "common_myths": [{"myth": "...", "reality": "..."}],
  "expert_perspectives": [{"expert_name": "...", "perspective": "...", "source_theory": "..."}],
  "factual_hooks": [{"data_point": "...", "author_source": "..."}],
  "overall_sources": ["Nguồn 1", "Nguồn 2"]
}
"""

prompt = RESEARCH_PROMPT_TEMPLATE.replace("{{ideal}}", ideal).replace("{{event}}", event)
response = llm_client.call_text(prompt)
print("--- RAW RESPONSE ---")
print(response)
print("--- END RAW RESPONSE ---")
