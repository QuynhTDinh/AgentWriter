# API & Skill Reference

**Project Name**: The Agent Copywriter System
**Version**: 2.0

## 1. Core Data Structures

### 1.1 Brand Profile (JSON)
Located in `data/brands/<brand>/voice_dna.json`.
```json
{
  "name": "NMMG",
  "archetype": "Sage / Ruler",
  "tone": ["Reflective", "Professional", "Deep"],
  "banned_words": ["giảm giá sốc", "xả kho"],
  "style_guide": "Use metaphors. No teen code."
}
```

### 1.2 The Context Dictionary
The shared state object passed through the workflow.
```python
context = {
    "user_prompt": "...",
    "brand_profile": {...},
    "file_content": "...",
    "insights_data": [...],
    "draft": "...",
    "final_post": "...",
    "review_data": {...}
}
```

## 2. Skill Catalog

### 2.1 QC Skills (New)
*   **InputAuditSkill**
    *   Input: `user_prompt`, `files`
    *   Output: `audit_status`
*   **OutlineCheckSkill**
    *   Input: `outline`, `intent`
    *   Output: `outline_status`, `feedback`
*   **FinalAuditSkill**
    *   Input: `final_post`, `brand_profile`
    *   Output: `score`, `safety_check`, `status`

### 2.2 Intelligence Skills
*   **InsightMinerSkill**
    *   Input: `file_content` or `user_prompt`
    *   Output: `insights` (List of unique angles)
*   **IntentParserSkill**
    *   Input: `user_prompt`
    *   Output: `plan` (Goal, Audience, Format)

### 2.3 Creation Skills
*   **DraftingSkill**
    *   Input: `plan`, `insights`, `template_name`
    *   Output: `draft_content`
*   **PolishingSkill**
    *   Input: `draft_content`, `brand_profile`
    *   Output: `final_post`
*   **VisualPrompterSkill**
    *   Input: `final_post`
    *   Output: `visual_concept` (Description for Midjourney)
