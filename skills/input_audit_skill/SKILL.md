---
name: InputAuditSkill
description: Validates input quality (Prompt, Brand, Files) before workflow execution.
version: 1.0
---

# Input Audit Skill

This skill acts as the first "Gatekeeper" in the Quality Control process. It audits the initial context ensuring that the system has enough information to proceed.

## Inputs
- `prompt` (str): The user's instruction.
- `files` (list, optional): List of file paths.
- `brand_name_hint` (str, optional): The brand name selected by the user.

## Outputs
- `audit_status` (str): "PASSED" or "FAILED".
- `audit_feedback` (str): Explanation if failed.
- `brand_profile` (dict): Loaded brand data (if valid).

## Logic
1.  **Prompt Check**: Must not be empty or too short (< 5 chars).
2.  **File Check**: If files are provided, do they exist and are they non-empty?
3.  **Brand Check**: If a brand is specified, can we load its profile? If not, flag a warning (fallback to Personal Voice).
