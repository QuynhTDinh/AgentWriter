---
name: FinalAuditSkill
description: Evaluates the final content for quality, brand compliance, and platform fit.
version: 2.0 (Upgraded from CritiqueSkill)
---

# Final Audit Skill

This skill acts as the "Quality Assurance" (QA) layer. It ensures the content is not just "good enough" but "excellent" and safe to publish.

## Inputs
- `final_post` (str): The content to check.
- `brand_dna` (str): Brand constraints.
- `platform` (str, optional): Target platform constraints.

## Outputs
- `audit_score` (0-10): Quality score.
- `audit_status` (str): "APPROVED", "REWRITE_NEEDED", "REJECTED".
- `safety_check` (str): "SAFE" or "VIOLATION".
- `review_data` (dict): Legacy support for dashboard.
