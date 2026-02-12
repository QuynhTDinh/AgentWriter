# System Architecture Document (SAD)

**Project Name**: The Agent Copywriter System
**Version**: 2.0

## 1. High-Level Architecture
The system follows a **Pipeline Architecture** (Pipe & Filter pattern), where data flows through a series of processing units called "Skills".

```mermaid
graph LR
    User[User / Dashboard] -->|Input + Brand| Orchestrator
    Orchestrator -->|Init| Workflow
    
    subgraph "The Workflow Engine"
        direction LR
        Step1(Input Audit) --> Step2(Research Skills)
        Step2 --> Step3(Intelligence Skills)
        Step3 --> Step4(Creation Skills)
        Step4 --> Step5(QC Skills)
    end
    
    Workflow -->|Final JSON| Dashboard
    Dashboard -->|Display| User
```

## 2. Component Design

### 2.1 The Orchestrator (`orchestrator.py`)
*   **Role**: Entry point. Parses CLI arguments, initializes Context, and loads the Workflow.
*   **Dependency**: Knows about all Workflows but knows nothing about specific Skills.

### 2.2 The Workflow Engine (`core/workflow_base.py`)
*   **Role**: Manages the sequence of steps.
*   **Context**: A shared Dictionary (`context = {}`) passed between steps.
*   **State Management**: Stateless execution (input -> processing -> output).

### 2.3 The Skill Pattern ("Skill-in-a-Box")
Each Skill is a self-contained module located in `skills/<skill_name>/`:
*   `impl.py`: Python logic (Data transformation, API calls).
*   `templates/*.txt`: LLM Prompts (The "Brain").
*   `SKILL.md`: Interface definition.

### 2.4 The Quality Control Layer
*   **InputAuditSkill**: Validates `context['prompt']` and `context['files']`.
*   **OutlineCheckSkill**: Uses LLM to critique `context['outline']`.
*   **FinalAuditSkill**: Uses LLM to score `context['final_post']` against `context['brand_profile']`.

## 3. Data Flow
1.  **Input**: User provides `Prompt` + `Brand Name`.
2.  **Context Injection**: System loads `Brand Profile` from `data/brands/`.
3.  **Transformation**: 
    *   Text -> Insight (JSON)
    *   Insight -> Draft (Markdown)
    *   Draft -> Polished Post (Markdown)
4.  **Output**: `final_result.json` saved to `data/history.json`.

## 4. Tech Stack
*   **Language**: Python 3.9+
*   **AI Model**: Google Gemini 1.5/2.0 Flash (via `core/llm_client.py`).
*   **Interface**: CLI (Command Line) + Lightweight HTML Dashboard.
