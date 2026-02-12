# Product Requirements Document (PRD)

**Project Name**: The Agent Copywriter System (AI Content Factory)
**Version**: 2.0 (Multi-Brand & QC Enabled)
**Date**: 2026-02-10

## 1. Executive Summary
The Agent Copywriter System is an AI-powered content production engine designed to automate the creation of high-quality, on-brand marketing content. Unlike generic chatbots, this system acts as a "Factory" with specialized agents (Skills) working in a pipeline to research, write, and verify content.

## 2. User Personas
*   **The Brand Manager**: Wants consistent brand voice across all channels.
*   **The Content Creator**: Wants to save time on drafting and focus on strategy.
*   **The Developer**: Wants a modular system to add new features (e.g., Image Gen) easily.

## 3. Core Features (Functional Requirements)

### 3.1 Multi-Brand Architecture
*   **Requirement**: System must switch "Personalities" dynamically based on input.
*   **Feature**: `Brand Profile` (JSON) containing Tone, Voice, Audience, and Banned Words.
*   **Workflow**: User inputs brand name -> System loads profile -> All skills adapt output.

### 3.2 Automated Workflows
*   **Viral Post**: From Idea -> Research -> Insight -> Draft -> Polish -> Final Post.
*   **Repurpose (Remix)**: From Long Article -> Twitter Thread / LinkedIn Post / FB Short.
*   **Brand Onboarding**: From URL/Doc -> Extracted Brand Profile (JSON).

### 3.3 Quality Control (The 3 Gates)
*   **Input Audit**: Automatically rejects bad prompts or missing files.
*   **Process Control**: Reviews "Outline" before drafting to ensure logic.
*   **Output Audit**: Checks "Brand Safety" and "Viral Potential" before publishing.

### 3.5 The "Story Engine" (Defensibility Layer)
*   **Problem**: Prompts and styles can be copied.
*   **Solution**: Proprietary Data (The User's Life).
*   **Feature**: `StoryRetrievalSkill` (RAG).
*   **Workflow**: 
    1.  User maintains a `data/stories/` folder (Markdown logs of personal experiences).
    2.  When writing about a topic (e.g., "Persistence"), AI searches this database.
    3.  AI injects a specific anecdote: *"Like the time I failed my first startup in 2015..."*
*   **Impact**: Makes the content 100% unique and uncopyable by competitors.
*   **Analytical Safe Mode**: If no relevant story is found, automatically switch to an objective "Analyst" persona to prevent hallucination of personal experiences.

## 4. Non-Functional Requirements
*   **Latency**: Full workflow should complete in under 60 seconds.
*   **Cost**: Optimized token usage (cache responses where possible).
*   **Scalability**: Adding a new Skill should not break existing Workflows.

## 5. Success Metrics
*   **Acceptance Rate**: > 80% of generated posts are used with minor edits.
*   **Brand Consistency**: 100% of posts must pass the `Brand Safety` check.
