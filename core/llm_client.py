
import os
import json
import requests
import sys
import hashlib
import time
import base64
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load .env file automatically
load_dotenv()

CACHE_DIR = ".llm_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

class LLMClient:
    """Wrapper class for LLM calls."""
    
    def call_text(self, prompt: str) -> str:
        """Router for LLM calls based on environment toggle."""
        # Force enable for now or check env
        return self._call_gemini_text(prompt)

    def _get_cache_key(self, prompt: str, model_name: str) -> str:
        content = f"{model_name}:{prompt}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def _get_cached_response(self, cache_key: str) -> str:
        cache_path = os.path.join(CACHE_DIR, f"{cache_key}.json")
        if os.path.exists(cache_path):
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f).get("response")
        return None

    def _save_to_cache(self, cache_key: str, prompt: str, response: str, model_name: str):
        cache_path = os.path.join(CACHE_DIR, f"{cache_key}.json")
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump({
                "model": model_name,
                "prompt": prompt,
                "response": response
            }, f, ensure_ascii=False, indent=2)

    def _call_gemini_text(self, prompt: str) -> str:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
             # Fallback for demo/testing without key
             print("Warning: No GEMINI_API_KEY found. Returning mock response.")
             return "这是模拟的回复 (Mock Response). Please set GEMINI_API_KEY."
        
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()
        
        # Check cache
        cache_key = self._get_cache_key(prompt, model_name)
        cached = self._get_cached_response(cache_key)
        if cached:
            return cached

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.7}
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            if response.status_code == 200:
                result = response.json()["candidates"][0]["content"]["parts"][0]["text"]
                self._save_to_cache(cache_key, prompt, result, model_name)
                return result
            else:
                print(f"Gemini Error {response.status_code}: {response.text}")
                return ""
        except Exception as e:
            print(f"Gemini Exception: {e}")
            return ""
    def call_vision(self, prompt: str, image_path: str) -> str:
        """Call Gemini with text and image."""
        return self._call_gemini_vision(prompt, image_path)

    def _call_gemini_vision(self, prompt: str, image_path: str) -> str:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
             return "Mock Vision Response: Image analyzed successfully."
        
        model_name = "gemini-2.0-flash" # Vision capable
        
        # Simple cache key based on prompt + file stats
        try:
            file_stats = os.stat(image_path)
            cache_key = hashlib.md5(f"{prompt}:{image_path}:{file_stats.st_size}".encode()).hexdigest()
            cached = self._get_cached_response(cache_key)
            if cached: return cached
        except:
            pass

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        
        try:
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")
        except Exception as e:
            return f"Error reading image: {e}"

        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": "image/jpeg", # Assumes jpeg/png
                            "data": image_data
                        }
                    }
                ]
            }]
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            if response.status_code == 200:
                result = response.json()["candidates"][0]["content"]["parts"][0]["text"]
                self._save_to_cache(cache_key, prompt, result, model_name)
                return result
            else:
                return f"Gemini Vision Error: {response.text}"
        except Exception as e:
             return f"Gemini Vision Exception: {e}"
# Singleton Instance
llm_client = LLMClient()

# --- BACKWARD COMPATIBILITY ---
def call_text(prompt: str) -> str:
    """Legacy function alias."""
    return llm_client.call_text(prompt)

def call_gemini_vision(prompt: str, image_path: str) -> str:
    """Legacy function alias for vision."""
    return llm_client.call_vision(prompt, image_path)
