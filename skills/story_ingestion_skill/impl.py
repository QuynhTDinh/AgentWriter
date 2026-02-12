
import os
import json
import shutil
import datetime
from core.skill_base import BaseSkill
from core.llm_client import llm_client

class StoryIngestionSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="StoryIngestionSkill")
        self.data_dir = "data/stories"
        self.inbox_dir = os.path.join(self.data_dir, "inbox")
        self.archive_dir = os.path.join(self.data_dir, "archive")
        self.db_file = os.path.join(self.data_dir, "story_db.json")
        
        # Ensure dirs exist
        os.makedirs(self.inbox_dir, exist_ok=True)
        os.makedirs(self.archive_dir, exist_ok=True)
        self.template_dir = os.path.join(os.path.dirname(__file__), "templates")

    def _load_template(self, template_name: str) -> str:
        path = os.path.join(self.template_dir, f"{template_name}.txt")
        if not os.path.exists(path):
            print(f"[StoryIngestionSkill] Warning: Template '{template_name}' not found. Using 'default'.")
            path = os.path.join(self.template_dir, "default.txt")
        
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def execute(self, context):
        print(f"--- [Skill] Running: {self.name} ---")
        
        files = [f for f in os.listdir(self.inbox_dir) if f.endswith(".md") or f.endswith(".txt")]
        if not files:
            print("📭 Inbox empty. No new stories to ingest.")
            return {"processed_count": 0}

        processed_count = 0
        new_entries = []
        
        # Load Prompt
        template = self._load_template("default")

        for filename in files:
            filepath = os.path.join(self.inbox_dir, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                
                if not content.strip():
                    continue

                # AI Extraction
                prompt = template.replace("{{content}}", content)
                response = llm_client.call_text(prompt)
                
                # Parse JSON
                cleaned = response.strip().replace("```json", "").replace("```", "")
                metadata = json.loads(cleaned)
                
                # Add System Data
                entry_id = datetime.datetime.now().strftime("%Y%m%d%H%M%S") + "_" + str(processed_count)
                entry = {
                    "id": entry_id,
                    "original_filename": filename,
                    "ingested_at": datetime.datetime.now().isoformat(),
                    "content": content, # Store full content for RAG
                    **metadata
                }
                
                new_entries.append(entry)
                processed_count += 1
                
                # Move to Archive
                shutil.move(filepath, os.path.join(self.archive_dir, filename))
                print(f"✅ Ingested: {filename} -> {metadata.get('title')}")

            except Exception as e:
                print(f"❌ Error processing {filename}: {e}")

        # Update DB
        if new_entries:
            current_db = []
            if os.path.exists(self.db_file):
                try:
                    with open(self.db_file, "r", encoding="utf-8") as f:
                        current_db = json.load(f)
                except:
                    current_db = []
            
            current_db.extend(new_entries)
            
            with open(self.db_file, "w", encoding="utf-8") as f:
                json.dump(current_db, f, indent=2, ensure_ascii=False)
                
        return {"processed_count": processed_count}
