import json
import os
from core.skill_base import BaseSkill

class StoryRetrievalSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="StoryRetrievalSkill")
        self.db_file = "data/stories/story_db.json"

    def execute(self, context):
        print(f"--- [Skill] Running: {self.name} ---")
        
        if context.get("no_story"):
            print("🚫 Story Retrieval Disabled (User Request).")
            return {"retrieved_story": "", "story_metadata": {}}
        
        # Extract Intent from multiple sources
        user_prompt = context.get("user_prompt", "")
        plan = context.get("plan", {})
        ideal = plan.get("ideal", "") if plan else ""
        
        intent = f"{user_prompt} {ideal}".strip()
        
        # In a real RAG, we'd embed this. For V1, we use simple keyword matching.
        
        if not os.path.exists(self.db_file):
            print("⚠️ Story DB not found. Skipping retrieval.")
            return {"retrieved_story": "", "story_metadata": {}}

        try:
            with open(self.db_file, "r", encoding="utf-8") as f:
                stories = json.load(f)
        except:
            return {"retrieved_story": ""}

        if not stories:
            return {"retrieved_story": ""}

        # LLM-based Semantic Search (RAG-lite)
        # Construct a mini-index for the LLM to choose from
        story_index = ""
        for i, story in enumerate(stories):
            story_index += f"ID {i}: Title: {story.get('title')} | Keywords: {', '.join(story.get('keywords', []))} | Summary: {story.get('summary')}\n"
            
        retrieval_prompt = f"""
        User Intent: "{intent}"
        
        Available Stories:
        {story_index}
        
        Task: Select the most relevant story ID (0-{len(stories)-1}) that perfectly illustrates the User Intent.
        If no story is relevant, return -1.
        
        Output format (JSON): {{"story_id": <int>, "reason": "why"}}
        """
        
        try:
            from core.llm_client import llm_client
            # print(f"DEBUG PROMPT:\n{retrieval_prompt}") # Uncomment if needed
            response = llm_client.call_text(retrieval_prompt)
            print(f"DEBUG RAW RESPONSE: {response}")
            
            cleaned = response.strip().replace("```json", "").replace("```", "")
            result = json.loads(cleaned)
            
            story_id = result.get("story_id", -1)
            
            if story_id != -1 and 0 <= story_id < len(stories):
                best_match = stories[story_id]
                print(f"✅ Found Story (LLM Match): {best_match.get('title')}")
                return {
                    "retrieved_story": best_match.get("content"),
                    "story_metadata": {
                        "title": best_match.get("title"),
                        "lesson": best_match.get("lesson")
                    }
                }
            else:
                print("Running without story injection (No relevant match found).")
                return {"retrieved_story": "", "story_metadata": {}}
                
        except Exception as e:
            print(f"⚠️ Retrieval Error: {e}")
            return {"retrieved_story": ""}
