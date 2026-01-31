# llm_client.py
"""Shared helper module for LLM integration."""

import os
import json
import requests
import sys
import hashlib
import time
from dotenv import load_dotenv

# Load .env file automatically
load_dotenv()

CACHE_DIR = ".llm_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

def get_cache_key(prompt: str, model_name: str) -> str:
    """Generate a unique hash for a prompt and model."""
    content = f"{model_name}:{prompt}"
    return hashlib.md5(content.encode('utf-8')).hexdigest()

def get_cached_response(cache_key: str) -> str:
    """Retrieve response from cache if it exists."""
    cache_path = os.path.join(CACHE_DIR, f"{cache_key}.json")
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            return json.load(f).get("response")
    return None

def save_to_cache(cache_key: str, prompt: str, response: str, model_name: str):
    """Save response to cache."""
    cache_path = os.path.join(CACHE_DIR, f"{cache_key}.json")
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump({
            "model": model_name,
            "prompt": prompt,
            "response": response
        }, f, ensure_ascii=False, indent=2)

def call_gemini_text(prompt: str) -> str:
    """Call Google Gemini API via REST."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or "your_actual_key_here" in api_key:
        sys.stderr.write("Error: Missing or invalid GEMINI_API_KEY in .env file.\n")
        raise ValueError("Missing GEMINI_API_KEY")
    
    model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash").strip()
    
    # Check cache first
    cache_key = get_cache_key(prompt, model_name)
    cached = get_cached_response(cache_key)
    if cached:
        return cached

    # v1beta often works better for newer models like 1.5-flash
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
    
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "topP": 0.95,
            "topK": 40,
            "maxOutputTokens": 4096,
        }
    }
    
    max_retries = 3
    retry_delay = 60 # Seconds to wait for 429

    for attempt in range(max_retries):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            
            if response.status_code == 429:
                if attempt < max_retries - 1:
                    sys.stderr.write(f"Gemini API 429 (Limit Reached). Retrying in {retry_delay}s... (Attempt {attempt+1}/{max_retries})\n")
                    time.sleep(retry_delay)
                    continue
                else:
                    sys.stderr.write("Gemini API 429: Quota exhausted for the day.\n")
                    response.raise_for_status()

            if response.status_code != 200:
                sys.stderr.write(f"Gemini API Error {response.status_code}: {response.text}\n")
                response.raise_for_status()
            
            data = response.json()
            result = data["candidates"][0]["content"]["parts"][0]["text"]
            
            # Save to cache
            save_to_cache(cache_key, prompt, result, model_name)
            
            return result
        except Exception as e:
            if attempt < max_retries - 1 and "429" in str(e):
                continue
            raise RuntimeError(f"Gemini API call failed: {str(e)}")

def call_text(prompt: str) -> str:
    """Router for LLM calls based on environment toggle."""
    if os.getenv("USE_REAL_LLM") == "1":
        return call_gemini_text(prompt)
    return ""
