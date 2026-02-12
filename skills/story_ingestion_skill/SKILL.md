---
name: StoryIngestionSkill
description: Reads raw story files, extracts metadata, and indexes them into the database.
version: 1.0
---

# Story Ingestion Skill

This skill turns raw text into structured data.

## Inputs
- `inbox_dir` (optional): Path to inbox. Default: `data/stories/inbox`.

## Outputs
- `processed_count` (int): Number of stories processed.
- `errors` (list): Any errors encountered.

## Logic
1.  List all `.md` or `.txt` files in `inbox_dir`.
2.  For each file:
    *   Read content.
    *   Call LLM to extract: `Topic`, `Emotion`, `Takeaway`, `Summary`.
    *   Add ID and Timestamp.
    *   Append to `data/stories/story_db.json`.
    *   Move raw file to `data/stories/archive/`.
