# app_dashboard.py
import os
import json
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Copywriter Studio Dashboard")

# Robust path handling
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
HISTORY_FILE = os.path.join(ROOT_DIR, "data", "history.json")

if not os.path.exists(HISTORY_FILE):
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump([], f)

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    # Use path relative to script location
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dashboard_path = os.path.join(base_dir, "dashboard", "index.html")
    if os.path.exists(dashboard_path):
        with open(dashboard_path, "r", encoding="utf-8") as f:
            return f.read()
    return f"<h1>Dashboard UI not found at {dashboard_path}!</h1>"

@app.get("/api/history")
async def get_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                return data
            except:
                return []
    return []

if __name__ == "__main__":
    import uvicorn
    print("🚀 Copywriter Studio Dashboard starting at http://localhost:8080")
    uvicorn.run(app, host="0.0.0.0", port=8080)
