
import os
from typing import Dict, Any, List
from core.skill_base import BaseSkill, SkillError
from utils import file_reader
from core import llm_client

class FileLoaderSkill(BaseSkill):
    """
    Skill to read files (PDF, Text, Images) from paths.
    Output: Adds 'file_contents' (list of dicts) to context.
    """
    def __init__(self):
        super().__init__(name="FileLoaderSkill", description="Reads file content from paths.")

    def validate_input(self, context: Dict[str, Any]) -> bool:
        if "file_paths" not in context:
            # It's okay to have no files, but the key should exist or we generally expect it from CLI context.
            # actually contexts can be partial.
            return True
        return True

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        file_paths = context.get("file_paths", [])
        if not file_paths:
            print(f"[FileLoader] No files provided.")
            return {"file_contents": []}

        results = []
        for path in file_paths:
            print(f"[FileLoader] Reading: {path}")
            data = file_reader.read_file(path)
            data["file_path"] = path # Add path for reference
            results.append(data)
            
        return {"file_contents": results}

class VisualAnalysisSkill(BaseSkill):
    """
    Skill to analyze images using Gemini Vision.
    Input: 'file_contents' from context.
    Output: Adds 'image_analysis' (text summary) to context.
    """
    def __init__(self):
        super().__init__(name="VisualAnalysisSkill", description="Analyzes images using AI Vision.")

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        file_contents = context.get("file_contents", [])
        image_analyses = []

        for item in file_contents:
            if item.get("type") == "image":
                path = item.get("file_path", "unknown info")
                print(f"[VisualAnalysis] Analyzing image: {path}")
                
                prompt = (
                    "Hãy mô tả chi tiết hình ảnh này để dùng làm nguyên liệu viết bài. "
                    "Tập trung vào: Bối cảnh, Cảm xúc, Các chi tiết nổi bật, Text trong ảnh (nếu có)."
                )
                img_data = {"mime_type": item["mime_type"], "data": item["content"]}
                
                try:
                    description = llm_client.call_gemini_vision(prompt, [img_data])
                    image_analyses.append(f"--- IMAGE ANALYSIS ({os.path.basename(path)}) ---\n{description}\n")
                except Exception as e:
                    print(f"[VisualAnalysis] Error analyzing {path}: {e}")
                    image_analyses.append(f"--- IMAGE ANALYSIS ERROR ({os.path.basename(path)}) ---\nCould not analyze image.\n")

        if not image_analyses:
            return {}

        # Merge with existing context string or create new key
        return {"image_analysis_text": "\n".join(image_analyses)}
