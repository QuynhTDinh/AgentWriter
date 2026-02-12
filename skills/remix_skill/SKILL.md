# Remix Skill

**ID**: `remix_skill`
**Type**: Content Generation
**Description**: Remixes the summary into multiple social media formats (Tweet, LinkedIn, Facebook).

## Inputs
- `content_summary`: The summary of the original content.
- `social_channels`: List of target channels (optional, defaults to all).

## Outputs
- `remixed_content`: Dictionary with keys for each channel (e.g., `twitter`, `linkedin`, `facebook`).
