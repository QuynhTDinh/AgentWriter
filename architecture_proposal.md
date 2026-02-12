# Architecture Upgrade Proposal: Workflow & Skill Pattern

## 1. Hiện trạng (Current State)
Hệ thống hiện tại hoạt động theo mô hình **Monolithic Agents**:
- `Orchestrator` gọi trực tiếp các Agent lớn (`Initiator`, `Analyst`, ...).
- Mỗi Agent là một "hộp đen" to: vừa chứa logic xử lý, vừa chứa Prompt, vừa gọi trực tiếp LLM.
- **Vấn đề**:
  - Khó kiểm soát lỗi chi tiết (khi Creator viết sai, ta phải sửa cả file Creator lớn).
  - Khó tái sử dụng (ví dụ: muốn dùng năng lực "nghiên cứu" của Analyst cho việc khác thì khó tách ra).
  - Khó mở rộng (muốn thêm bước "Check Policy" vào giữa thì phải sửa code cứng).

## 2. Mô hình Mục tiêu (Target Architecture: Workflow & Skill)
Dựa trên sơ đồ bạn cung cấp, chúng ta sẽ chuyển sang kiến trúc **Modular**:

### A. Khái niệm
1.  **Workflow (Quy trình)**:
    - Là "Kịch bản" điều phối. Nó không làm việc cụ thể, nó chỉ ra lệnh.
    - Ví dụ: Workflow *'Viết bài Viral'* sẽ có kịch bản: "Mời Skill Đọc hiểu -> Mời Skill Nghiên cứu -> Mời Skill Viết -> Mời Skill Kiểm duyệt".
    - Nó định nghĩa **Luồng đi (Flow)** và **Xử lý lỗi (Error Handling)**.

2.  **Skill (Kỹ năng)**:
    - Là các đơn vị năng lực cốt lõi, nhỏ gọn và chuyên biệt.
    - Mỗi Skill chỉ làm TỐT một việc duy nhất.
    - Skill chứa: Prompt Template + Logic gọi LLM + Validation (tự kiểm tra kết quả).
    - Ví dụ:
        - `Skill: ExtractInsight` (Chỉ chuyên rút insight từ text).
        - `Skill: DraftPost` (Chỉ chuyên viết nháp).
        - `Skill: PolicyCheck` (Chỉ chuyên soi lỗi vi phạm).

### B. Sơ đồ Cải tiến
```mermaid
graph TD
    User[User Request] --> Orchestrator

    subgraph "Workflows Layer (Kịch bản)"
        WF1[Viral Post Workflow]
        WF2[Brand Audit Workflow]
    end

    subgraph "Skills Layer (Năng lực)"
        S1[Skill: Document Reader]
        S2[Skill: Insight Miner]
        S3[Skill: Copywriter]
        S4[Skill: Critic]
    end

    subgraph "Core Layer"
        LLM[Gemini 2.0 Flash]
        Mem[Memory/Context]
    end

    Orchestrator --> WF1
    Orchestrator --> WF2

    WF1 --> S1
    WF1 --> S2 --> S3 --> S4
    
    S1 --> LLM
    S2 --> LLM
    S3 --> LLM
    S4 --> LLM
```

## 3. Lộ trình Triển khai (Implementation Plan)

### Giai đoạn 1: Tái cấu trúc thư mục (Refactoring)
Tạo cấu trúc thư mục mới rõ ràng hơn:
```
Agent Copywriter/
├── core/               # LLM Client, Config
├── skills/             # (NEW) Chứa các kỹ năng nguyên tử
│   ├── reader_skill.py
│   ├── analyst_skill.py
│   ├── writer_skill.py
│   └── critic_skill.py
├── workflows/          # (NEW) Chứa các file định nghĩa kịch bản
│   ├── viral_post_workflow.py
│   └── ...
└── orchestrator.py     # Chỉ còn nhiệm vụ chọn Workflow để chạy
```

### Giai đoạn 2: Tách Agent thành Skills
- **InitiatorAgent** -> `InputParserSkill`, `NicheDiscoverySkill`
- **AnalystAgent** -> `ResearchSkill`, `InsightExtractionSkill`
- **CreatorAgent** -> `DraftingSkill`, `PolishingSkill`
- **ValidatorAgent** -> `ComplianceSkill`, `VisualPromptSkill`

### Giai đoạn 3: Xây dựng Workflow Engine
- Viết class `Workflow` cho phép chạy tuần tự các Skill.
- Thêm cơ chế **Retry**: Nếu Skill A thất bại, Workflow có thể yêu cầu thử lại hoặc chuyển hướng.

### Giai đoạn 4: Migration
- Chuyển logic cũ sang kiến trúc mới mà không làm gián đoạn luồng công việc hiện tại.

## Lợi ích
1.  **Dễ dàng Debug**: Nếu bài viết dở, chỉ cần tuning `DraftingSkill`. Nếu đọc file lỗi, chỉ cần sửa `ReaderSkill`.
2.  **Linh hoạt**: Bạn có thể tạo Workflow mới "Tóm tắt sách" chỉ bằng cách ghép `ReaderSkill` + `SummarySkill` mà không cần code lại từ đầu.
3.  **Chính xác hơn**: Mỗi Skill có thể có prompt chuyên biệt và kiểm tra đầu ra (Output Validation) kỹ càng hơn trước khi trả về cho Workflow.
