# Brand Analyzer Skill

**ID**: `brand_analyzer_skill`
**Type**: Analysis
**Description**: Analyzes raw text content (from websites, documents) to extract a structured Brand Profile (Voice, Tone, Audience, Key Values).

## Inputs
- `file_contents`: List of file/text content.
- `brand_name`: Name of the brand (optional, for context).

## Outputs
- `brand_profile`: Dictionary containing:
    - `voice_traits`: Adjectives describing the voice (e.g., Professional, Witty).
    - `audience_persona`: Description of the target audience.
    - `key_values`: Core values.
    - `writing_style`: Specific instructions (e.g., "Use emojis", "Short sentences").
    - `do_not_use`: Negative constraints.
