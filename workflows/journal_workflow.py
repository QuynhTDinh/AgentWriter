
import os
from core.workflow_base import BaseWorkflow
from datetime import datetime

class JournalWorkflow(BaseWorkflow):
    """
    A simple CLI workflow to interview the user and save a daily story.
    """
    def __init__(self):
        super().__init__(name="JournalWorkflow")

    def execute(self):
        print("\n🎙️ [AI Assistant] Chào Quỳnh! Hôm nay bạn có gì đặc biệt muốn kể không?")
        print("(Gợi ý: Một thành công nhỏ? Một bài học xương máu? Hay một khoảnh khắc đáng nhớ?)")
        print("--- Gõ nội dung bên dưới rồi nhấn Enter 2 lần để kết thúc ---\n")
        
        lines = []
        while True:
            try:
                line = input()
                if not line:
                    break
                lines.append(line)
            except EOFError:
                break
        
        content = "\n".join(lines)
        if not content.strip():
            print("👋 Không có nội dung. Hẹn gặp lại!")
            return {}

        # Save to Inbox
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"journal_{timestamp}.md"
        inbox_dir = "data/stories/inbox"
        os.makedirs(inbox_dir, exist_ok=True)
        
        filepath = os.path.join(inbox_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
            
        print(f"\n✅ Đã lưu vào {filepath}")
        print("⏳ Đang xử lý để nạp vào 'Kho Ký Ức'...")
        
        # Trigger Ingestion Skill immediately
        from skills.story_ingestion_skill import StoryIngestionSkill
        ingestion_skill = StoryIngestionSkill()
        result = ingestion_skill.execute({})
        
        print(f"✨ Xong! Đã nạp {result.get('processed_count', 0)} câu chuyện vào database.")
        print("Lần tới viết bài, mình sẽ nhớ chi tiết này!")
        
        return {"status": "SUCCESS", "saved_file": filepath}
