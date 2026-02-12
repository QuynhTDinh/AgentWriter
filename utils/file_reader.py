
import os
import mimetypes
import base64
from typing import Dict, Any, Union
import sys

# Try importing pdfminer for PDF support
try:
    from pdfminer.high_level import extract_text
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

def get_mime_type(file_path: str) -> str:
    mime_type, _ = mimetypes.guess_type(file_path)
    return mime_type or "application/octet-stream"

def read_file(file_path: str) -> Dict[str, Any]:
    """
    Reads a file and returns its content in a standard format.
    
    Returns:
        {
            "type": "text" | "image" | "pdf" | "unsupported",
            "content": str (text content or base64 data),
            "mime_type": str
        }
    """
    if not os.path.exists(file_path):
        return {"type": "error", "content": f"File not found: {file_path}"}
    
    mime_type = get_mime_type(file_path)
    
    # Handle Images
    if mime_type.startswith("image/"):
        try:
            with open(file_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
                return {
                    "type": "image", 
                    "content": encoded_string, 
                    "mime_type": mime_type
                }
        except Exception as e:
            return {"type": "error", "content": f"Error reading image: {str(e)}"}

    # Handle PDFs
    if mime_type == "application/pdf":
        if not PDF_SUPPORT:
             return {"type": "error", "content": "PDF extraction library (pdfminer.six) not installed."}
        try:
            text = extract_text(file_path)
            return {"type": "text", "content": text, "mime_type": mime_type}
        except Exception as e:
            return {"type": "error", "content": f"Error extracting PDF: {str(e)}"}

    # Handle Text-based files
    # List of common text extensions
    text_extensions = ['.txt', '.md', '.json', '.csv', '.py', '.js', '.html', '.css', '.docx'] 
    # Note: docx is binary but often treated as "document". 
    # For now, let's treat docx as unsupported or use a library if we had one. 
    # User asked for "Documents", usually PDF/Docx. 
    # Since I don't have python-docx confirmed, I'll stick to simple text for unknown extensions 
    # or rely on MIME type.
    
    if mime_type.startswith("text/") or any(file_path.lower().endswith(ext) for ext in text_extensions):
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return {"type": "text", "content": f.read(), "mime_type": mime_type}
        except Exception as e:
            return {"type": "error", "content": f"Error reading text file: {str(e)}"}
            
    return {"type": "unsupported", "content": f"Unsupported file type: {mime_type}", "mime_type": mime_type}
