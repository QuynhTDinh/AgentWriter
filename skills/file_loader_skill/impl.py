from typing import Dict, Any
from core.skill_base import BaseSkill
from utils import file_reader

class FileLoaderSkill(BaseSkill):
    """
    Skill to read files (PDF, Text, Images) from paths.
    Output: Adds 'file_contents' (list of dicts) to context.
    """
    def __init__(self):
        super().__init__(name="FileLoaderSkill", description="Reads file content from paths.")

    def validate_input(self, context: Dict[str, Any]) -> bool:
        # It's okay to have no files, but the key should exist or we generally expect it from CLI context.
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
