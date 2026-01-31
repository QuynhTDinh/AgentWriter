# Copywriter Studio 🚀

Professional Multi-Agent AI System for High-Conversion Content Generation.

## 📁 Project Structure

```bash
├── agents/             # Specialized AI Agents (Initiator, Analyst, Creator, Validator, Learner)
├── core/               # Core engine components (LLM Client, Base logic)
├── data/               # Configuration & Brand DNA
│   ├── brands/         # Brand-specific profiles (Identity, Voice, Pillars)
│   └── history.json    # Central post registry
├── web/                # Real-time Content Dashboard
├── outputs/            # Archive of generated JSON results
├── utils/              # Development & Maintenance scripts
└── orchestrator.py     # Main Entry Point (The Pipeline Engine)
```

## 🚀 Getting Started

### 1. Installation
```bash
pip install -r requirements.txt (fastapi, uvicorn, requests, python-dotenv)
```

### 2. Run the Dashboard
```bash
python3 web/app_dashboard.py
```

### 3. Generate Content
```bash
python3 orchestrator.py --brand [brand_id] --ideal "[Subject]"
```

## 🛠 Features
- **Multi-Brand Isolation**: Manage multiple business identities from a single codebase.
- **Hierarchical Agents**: 4-Layer decision making process (Planning -> Intel -> Creative -> Quality).
- **Voice DNA Mimicry**: Differentiates between Corporate Authority and Personal Authenticity.
- **Interactive Dashboard**: Modern Glassmorphism UI with real-time logging and clipboard support.
