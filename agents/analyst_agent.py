# research_agent.py
"""ResearchAgent (Integrated) - Research & Insight Generation in one call.
"""

import os
import json
import argparse
import re
from typing import Dict, Any, List

from core import llm_client

INTEGRATED_PROMPT_TEMPLATE = """
Bạn là một chuyên gia nghiên cứu thị trường, tâm lý xã hội và chiến lược nội dung cao cấp.
Dựa trên mục tiêu (Ideal) và bối cảnh (Event) dưới đây, hãy thực hiện một nghiên cứu sâu và đề xuất 3 insight giá trị.

### ĐẦU VÀO:
- Ideal: {{ideal}}
- Event: {{event}}

### PHẦN 1: NGHIÊN CỨU (Yêu cầu trích dẫn nguồn rõ ràng)
Hãy cung cấp các thông tin sau:
1. **Market Context**: Hiện tại cộng đồng (LinkedIn, Substack, Facebook) đang nói gì về vấn đề này? Kèm theo nguồn hoặc tên trào lưu.
2. **Common Myths**: Những quan niệm sai lầm phổ biến hiện nay.
3. **Expert Perspectives & Theories**: Các học thuyết, mô hình (ví dụ: mô hình tâm lý Y, học thuyết X) hoặc góc nhìn từ các chuyên gia cụ thể.
4. **Factual Hooks & Data**: Các con số, dữ liệu nghiên cứu hoặc câu nói nổi tiếng (ghi rõ tác giả).
5. **Overall Sources**: Danh sách các nguồn đã sử dụng.

### PHẦN 2: THIẾT KẾ INSIGHTS (Dựa trên nghiên cứu ở trên)
Hãy tạo ra **3 insight** khác nhau, mỗi insight gồm:
- **context**: 1-2 câu mô tả bối cảnh người dùng.
- **tension**: Mâu thuẫn thầm kín (Muốn X nhưng ngại Y).
- **hidden_motivation**: Khao khát thực sự đằng sau.
- **insight**: Câu chốt tóm tắt Tension + Motivation.

### YÊU CẦU TRẢ VỀ ĐỊNH DẠNG JSON DUY NHẤT:
{
  "research": {
    "market_context": "...",
    "common_myths": [{"myth": "...", "reality": "..."}],
    "expert_perspectives": [{"expert_name": "...", "perspective": "...", "source_theory": "..."}],
    "factual_hooks": [{"data_point": "...", "author_source": "..."}],
    "overall_sources": ["Nguồn 1", "Nguồn 2"]
  },
  "insights": [
    {"context": "...", "tension": "...", "hidden_motivation": "...", "insight": "..."},
    {"context": "...", "tension": "...", "hidden_motivation": "...", "insight": "..."},
    {"context": "...", "tension": "...", "hidden_motivation": "...", "insight": "..."}
  ]
}
### YÊU CẦU TRẢ VỀ:
CHỈ trả về một khối JSON duy nhất. Hãy viết ngắn gọn, súc tích để tránh vượt quá giới hạn độ dài.

{
  "research": { ... },
  "insights": [ ... ]
}
"""

def repair_json(json_str: str) -> str:
    """Attempts to fix truncated or slightly invalid JSON."""
    json_str = json_str.strip()
    if not json_str.startswith('{'):
        return json_str
    
    # Remove trailing commas before closing braces/brackets
    json_str = re.sub(r',\s*}', '}', json_str)
    json_str = re.sub(r',\s*]', ']', json_str)
    
    # Try to balance braces
    open_braces = json_str.count('{')
    close_braces = json_str.count('}')
    open_brackets = json_str.count('[')
    close_brackets = json_str.count(']')
    
    # If it ends abruptly inside a string
    if json_str.count('"') % 2 != 0:
        json_str += '"'
        
    for _ in range(open_brackets - close_brackets):
        json_str += ']'
    for _ in range(open_braces - close_braces):
        json_str += '}'
        
    return json_str

class AnalystAgent:
    def __init__(self):
        pass

    def perform_research_and_insights(self, ideal: str, event: str, pillars: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Runs the integrated research and insight generation process."""
        prompt = INTEGRATED_PROMPT_TEMPLATE.replace("{{ideal}}", ideal).replace("{{event}}", event)
        
        if pillars:
            pillars_str = json.dumps(pillars, ensure_ascii=False, indent=2)
            prompt = f"BẠN PHẢI BÁM SÁT CÁC CONTENT PILLARS CỦA BRAND SAU ĐÂY:\n{pillars_str}\n\n" + prompt

        # Adding Core Instructions if available (optional but good)
        config_path = "data/core_instructions.json"
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    core_data = json.load(f)
                    prompt = f"CORE INSTRUCTIONS:\nPersona: {core_data.get('global_persona')}\n\n" + prompt
            except:
                pass

        raw_response = llm_client.call_text(prompt)
        
        try:
            # More robust JSON extraction
            json_match = re.search(r'\{.*\}', raw_response, re.DOTALL)
            if json_match:
                clean_raw = json_match.group(0)
                clean_raw = repair_json(clean_raw)
                return json.loads(clean_raw)
            else:
                # If no full match, try to find the start and repair
                start_idx = raw_response.find('{')
                if start_idx != -1:
                    clean_raw = repair_json(raw_response[start_idx:])
                    return json.loads(clean_raw)
                raise ValueError("No JSON found in response")
        except Exception as e:
            import sys
            sys.stderr.write(f"[ResearchAgent] Error parsing JSON: {e}\n")
            return {
                "research": {
                    "market_context": "N/A",
                    "common_myths": [],
                    "expert_perspectives": [],
                    "factual_hooks": [],
                    "overall_sources": []
                },
                "insights": []
            }

def main():
    parser = argparse.ArgumentParser(description="Run ResearchAgent (Integrated) from CLI")
    parser.add_argument("--ideal", required=True)
    parser.add_argument("--event", required=True)
    args = parser.parse_args()
    
    agent = ResearchAgent()
    result = agent.perform_research_and_insights(args.ideal, args.event)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
