---
description: How to generate a post from attached images and documents
---
# Generate Post from Files

This workflow describes how to use the Agent Copywriter to generate content by analyzing images and documents.

## Prerequisites
- Ensure `pdfminer.six` is installed: `pip install pdfminer.six`
- Ensure `.env` has a valid `GEMINI_API_KEY`.

## Usage
Run the orchestrator with the `--files` argument. You can provide multiple files (images or documents).

```bash
python3 orchestrator.py --prompt "Viết bài về nội dung này" --files /path/to/image.jpg /path/to/document.pdf --verbose
```

## How it works
1. **File Analysis**:
   - **Images**: Sent to Gemini Vision (Multimodal) to generate a detailed textual description of the scene, emotions, and details.
   - **Documents (PDF/Text)**: Text is extracted using `pdfminer`.
2. **Context Fusion**: The extracted text and image descriptions are merged into a "Context" block.
3. **Idea Generation**: The Initiator Agent uses this context to determine the best "Ideal" (Core Message) and "Event" (Situation) for the post.
4. **Drafting**: The Analyst and Creator agents proceed as normal to write the post based on this derived strategy.

## Supported Formats
- **Images**: JPEG, PNG, WEBP, HEIC (converted by API)
- **Documents**: PDF, TXT, MD, JSON
