
import json
import re
from typing import Dict, Any, List
from core.skill_base import BaseSkill, SkillError
from core import llm_client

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

INSIGHT_MINER_PROMPT = """
Bạn là một Chuyên gia Nghiên cứu Insight (Insight Researcher).
Nhiệm vụ: Tìm ra 3 góc nhìn (Insight) sâu sắc nhất từ dữ liệu đầu vào.

### INPUT DATA:
- Ideal (Mục tiêu): {{ideal}}
- Event (Bối cảnh): {{event}}
- Document Context: {{context}}

### YÊU CẦU:
1. Hãy tìm những góc nhìn "ngược dòng" (Counter-intuitive), nỗi đau thầm kín (Hidden pains), hoặc sự thật ngầm hiểu (Truths).
2. TRẢ VỀ JSON DUY NHẤT:
{
  "insights": [
    {
      "angle_name": "Tên góc nhìn",
      "description": "Mô tả chi tiết insight này",
      "reasoning": "Tại sao insight này hiệu quả?"
    },
    ... (3 insights)
  ]
}
"""

class IntentParserSkill(BaseSkill):
    """
    Parses user prompt and context into structured intent data.
    """
    def __init__(self):
        super().__init__(name="IntentParserSkill", description="Extracts intent from prompt and files.")

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_prompt = context.get("user_prompt", "")
        file_contents = context.get("file_contents", [])
        image_analysis = context.get("image_analysis_text", "")
        
        # Merge file context
        full_context = ""
        for item in file_contents:
            if item.get("type") == "text":
                full_context += f"\n--- DOC ({item.get('file_path')}) ---\n{item.get('content')}\n"
        
        full_context += f"\n{image_analysis}"

        prompt = INPUT_PARSER_PROMPT.replace("{{prompt}}", user_prompt)
        prompt = prompt.replace("{{context}}", full_context)
        
        raw = llm_client.call_text(prompt)
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            parsed = json.loads(json_match.group(0)) if json_match else {}
            
            # Merge with existing plan (CLI args take precedence if they exist, 
            # but usually CLI args set initial context. Here we want parsed to fill gaps
            # OR we want CLI to override parsed? 
            # Decision: CLI args (in context['plan']) should override LLM guess if provided.
            
            existing_plan = context.get("plan", {})
            
            # Update parsed with existing values if they are non-empty
            for k, v in existing_plan.items():
                if v: 
                    parsed[k] = v
            
            # Return parsed data merged into a 'plan' key
            return {
                "plan": parsed,
                "full_context_text": full_context 
            }
        except Exception as e:
            print(f"[IntentParser] Failed to parse JSON: {e}")
            return {"plan": {}}

class InsightMinerSkill(BaseSkill):
    """
    Mines insights from the plan and context.
    """
    def __init__(self):
        super().__init__(name="InsightMinerSkill", description="Mines deep insights from context.")

    def validate_input(self, context: Dict[str, Any]) -> bool:
        if "plan" not in context:
            raise SkillError("Missing 'plan' in context. Run IntentParserSkill first.")
        return True

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        plan = context.get("plan", {})
        ideal = plan.get("ideal", "")
        event = plan.get("event", "")
        full_context = context.get("full_context_text", "")
        
        prompt = INSIGHT_MINER_PROMPT.replace("{{ideal}}", str(ideal))
        prompt = prompt.replace("{{event}}", str(event))
        prompt = prompt.replace("{{context}}", str(full_context))
        
        raw = llm_client.call_text(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            insights = json.loads(json_match.group(0)) if json_match else {}
            return {"insights_data": insights}
        except Exception as e:
            print(f"[InsightMiner] Failed to parse JSON: {e}")
            return {"insights_data": {}}
