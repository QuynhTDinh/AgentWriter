---
name: StoryRetrievalSkill
description: Finds relevant personal stories from the database to inject into content.
version: 1.0
---

# Story Retrieval Skill

This skill searches the user's "Memory Bank" (`story_db.json`) for relevant anecdotes.

## Inputs
- `intent` (str): The goal of the post.
- `keywords` (list): Extracted keywords from the topic.

## Outputs
- `retrieved_story` (str): The content of the most relevant story.
- `story_metadata` (dict): Title, Lesson, etc.

## Logic
1.  Load `story_db.json`.
2.  Compare `intent`/`keywords` with Story `tags`/`topics`.
3.  (Simple V1): Keyword matching or random selection from matching emotion.
4.  Return the best match.
