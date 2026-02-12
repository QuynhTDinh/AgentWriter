# initiator_agent.py
"""InitiatorAgent - Layer 1: Strategic Planning.
Integrates InputAgent and DiscoveryAgent for manual and autonomous topic discovery.
"""

import os
import json
import re
from typing import Dict, Any, Optional, List
from core import llm_client
from utils import file_reader

INPUT_PARSER_PROMPT = """
Bạn là một chuyên gia phân tích yêu cầu nội dung. 
Dựa trên yêu cầu tự nhiên của người dùng và TÀI LIỆU/HÌNH ẢNH đính kèm (nếu có), hãy trích xuất các thông số sau:

### YÊU CẦU CỦA NGƯỜI DÙNG:
"{{prompt}}"

### THÔNG TIN TỪ TÀI LIỆU/HÌNH ẢNH ĐÍNH KÈM:
"{{context}}"

### CÁC TRƯỜNG CẦN TRÍCH XUẤT (TRẢ VỀ JSON):
{
  "ideal": "Mục tiêu cốt lõi hoặc Thông điệp chính từ tài liệu/ảnh (1 câu chân phương)",
  "event": "Bối cảnh, tình huống, hoặc mô tả chi tiết nội dung từ tài liệu/ảnh (2-3 câu). Nếu là ảnh, mô tả chi tiết.",
  "brand": "Tên file brand (viết thường, ví dụ: brand)",
  "framework": "Tên framework nếu có (ví dụ: AIDA, PAS)",
  "format": "Định dạng nội dung nếu có (ví dụ: storytelling, listicle)"
}
"""

DISCOVERY_PROMPT_TEMPLATE = """
Bạn là một Chuyên gia Chiến lược Nội dung (Content Strategist) xuất sắc. 
Nhiệm vụ của bạn là tìm ra 3 ý tưởng nội dung (Ideal & Event) độc đáo cho ngách: {{niche}}.

### CONTEXT:
- Brand Info: {{brand_context}}
- Personal Voice DNA: {{voice_dna}}

### YÊU CẦU:
1. Hãy tìm những góc nhìn "ngược dòng" (Counter-intuitive), những nỗi đau thầm kín (Hidden pains), hoặc những quan niệm sai lầm (Myths) trong ngách này.
2. Với mỗi ý tưởng, hãy cung cấp:
   - **ideal**: Thông điệp cốt lõi mạnh mẽ (1 câu).
   - **event**: Bối cảnh thực tế hoặc tình huống cụ thể (1-2 câu).
   - **score**: Tự đánh giá từ 1-10 dựa trên độ "chạm" và tính độc bản (Uniqueness).
   - **reasoning**: Giải thích tại sao ý tưởng này lại hiệu quả.

### TRẢ VỀ ĐỊNH DẠNG JSON DUY NHẤT:
{
  "proposals": [
    {
      "ideal": "...",
      "event": "...",
      "score": 9,
      "reasoning": "..."
    }
  ]
}
"""

class InitiatorAgent:
    def __init__(self):
        pass

    def analyze_file_inputs(self, file_paths: List[str]) -> str:
        """Reads files (image/doc) and returns a text summary of their content."""
        full_context = []
        
        for path in file_paths:
            if not os.path.exists(path):
                continue
                
            res = file_reader.read_file(path)
            if res["type"] == "text":
                full_context.append(f"--- DOCUMENT CONTENT ({os.path.basename(path)}) ---\n{res['content']}\n")
                
            elif res["type"] == "image":
                # Convert image to description using LLM
                prompt = (
                    "Hãy mô tả chi tiết hình ảnh này để dùng làm nguyên liệu viết bài. "
                    "Tập trung vào: Bối cảnh, Cảm xúc, Các chi tiết nổi bật, Text trong ảnh (nếu có)."
                )
                img_data = {"mime_type": res["mime_type"], "data": res["content"]}
                description = llm_client.call_gemini_vision(prompt, [img_data])
                full_context.append(f"--- IMAGE ANALYSIS ({os.path.basename(path)}) ---\n{description}\n")
                
            elif res["type"] == "error":
                print(f"Warning: {res['content']}")
                
        return "\n".join(full_context)

    def parse_prompt(self, user_prompt: str, file_paths: List[str] = None) -> Dict[str, Any]:
        """Parses natural language prompt + files into parameters."""
        file_context = ""
        if file_paths:
            print("Processing attached files...")
            file_context = self.analyze_file_inputs(file_paths)
            
        prompt = INPUT_PARSER_PROMPT.replace("{{prompt}}", user_prompt)
        prompt = prompt.replace("{{context}}", file_context)
        
        raw = llm_client.call_text(prompt)
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            return json.loads(json_match.group(0)) if json_match else {}
        except:
            return {}

    def discover_niche(self, niche: str) -> Dict[str, Any]:
        """Autonomously scouts for ideas in a niche."""
        brand_path = "data/brand.json"
        voice_path = "data/personal_voice.json"
        
        brand_context = "{}"
        if os.path.exists(brand_path):
            with open(brand_path, "r", encoding="utf-8") as f:
                brand_context = f.read()
                
        voice_dna = "{}"
        if os.path.exists(voice_path):
            with open(voice_path, "r", encoding="utf-8") as f:
                voice_dna = f.read()

        prompt = DISCOVERY_PROMPT_TEMPLATE.replace("{{niche}}", niche)
        prompt = prompt.replace("{{brand_context}}", brand_context)
        prompt = prompt.replace("{{voice_dna}}", voice_dna)
        
        raw = llm_client.call_text(prompt)
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group(0))
                proposals = result.get("proposals", [])
                if proposals:
                    return max(proposals, key=lambda x: x.get("score", 0))
            return {}
        except:
            return {}
