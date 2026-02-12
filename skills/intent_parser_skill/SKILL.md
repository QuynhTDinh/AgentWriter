# Intent Parser Skill

**ID**: `intent_parser_skill`
**Type**: Research/Analysis
**Description**: Parses user prompts and context to extract structured intent (`ideal`, `event`, etc.).

## Inputs
- `user_prompt`: The raw user command.
- `file_contents`: List of file data.
- `image_analysis_text`: Analysis of images.

## Outputs
- `plan`: Structured Dictionary with parsed intent.
- `full_context_text`: Consolidated text context.
