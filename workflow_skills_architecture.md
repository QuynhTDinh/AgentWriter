# Architecture Report: Workflow & Skills (The Agentic Pattern)
**Date**: 2026-02-10
**Focus**: Modular AI System Design for Scalability.

## 1. Core Philosophy: "Atomic & Composable"
Thay vì xây dựng một con AI khổng lồ làm tất cả mọi việc (Monolithic), chúng ta chia nhỏ trí tuệ nhân tạo thành các khối nguyên tử gọi là **Skills**. Các Skills này được lắp ghép lại với nhau theo một kịch bản gọi là **Workflow**.

*   **Skill**: Một khả năng cụ thể, đơn lẻ (Ví dụ: Đọc file, Tóm tắt, Viết nháp, Phản biện).
*   **Workflow**: Một dây chuyền sản xuất (Pipeline) phối hợp các Skill để hoàn thành một nhiệm vụ lớn (Ví dụ: Viết bài Viral, Tái chế nội dung).

---

## 2. The "Skill-in-a-Box" Structure (Cấu Trúc Hộp)
Mỗi Skill không chỉ là một file code. Nó là một gói (package) độc lập, chứa mọi thứ nó cần để hoạt động.

### Folder Structure (Chuẩn hóa)
```text
skills/
└── <skill_name>/           # Tên Skill (ví dụ: drafting_skill)
    ├── SKILL.md            # [Tài liệu] Input, Output, Cách dùng. (Cho AI/Dev đọc)
    ├── impl.py             # [Logic] Code Python xử lý dữ liệu, gọi LLM.
    ├── __init__.py         # [Export] Để workflow import dễ dàng.
    └── templates/          # [Trí tuệ] Chứa các Prompt.
        ├── default.txt     # Prompt mặc định.
        ├── analytical.txt  # Biến thể 1.
        └── storytelling.txt # Biến thể 2.
```

### Tại sao cấu trúc này ưu việt?
1.  **Separation of Concerns (Tách biệt)**:
    *   **Logic (Python)**: Xử lý file, API call, JSON parsing. (Dành cho Coder).
    *   **Intelligence (Prompt)**: Chứa giọng văn, tư duy, yêu cầu. (Dành cho Content Creator/Prompt Engineer).
    *   *Lợi ích*: Bạn có thể sửa giọng văn của AI bằng cách sửa file `.txt` mà không sợ làm hỏng code.

2.  **Portable (Di động)**:
    *   Bạn có thể copy thư mục `summarizer_skill` sang một dự án khác (ví dụ: Chatbot CSKH) và nó chạy ngay lập tức. Không phụ thuộc vào dự án cũ.

3.  **Self-Documenting (Tự tài liệu hóa)**:
    *   File `SKILL.md` đóng vai trò như bản hướng dẫn sử dụng. Một Agent khác (như Supervisor) có thể đọc file này để hiểu Skill đó làm gì và tự động gọi nó (Dynamic Tool Calling).

---

## 3. The Linear Workflow Engine (Cơ chế Dòng chảy)
Workflow đóng vai trò là "Nhạc trưởng" (Orchestrator).

### Nguyên tắc hoạt động:
1.  **Shared Context (Bối cảnh chung)**: Một từ điển `context = {}` được truyền qua từng bước.
2.  **Data Transformation (Biến đổi dữ liệu)**:
    *   Bước 1 (Đọc): `context['file_paths']` -> `context['file_content']`.
    *   Bước 2 (Tóm tắt): `context['file_content']` -> `context['summary']`.
    *   Bước 3 (Viết): `context['summary']` -> `context['draft']`.
3.  **Stateless Steps**: Các Skill không lưu trạng thái riêng. Chúng chỉ nhận Input từ Context và trả Output vào Context.

### Code Pattern (Mẫu thiết kế):
```python
class ViralPostWorkflow(BaseWorkflow):
    def __init__(self):
        super().__init__()
        # Định nghĩa quy trình rõ ràng, dễ đọc
        self.add_step(FileLoaderSkill())      # 1. Nạp nguyên liệu
        self.add_step(VisualAnalysisSkill())  # 2. Nhìn tranh
        self.add_step(InsightMinerSkill())    # 3. Tìm Insight
        self.add_step(DraftingSkill())        # 4. Viết nháp
        self.add_step(PolishingSkill())       # 5. Mài giũa (Voice)
```

---

## 4. Scalability (Khả năng Mở rộng)

### Dễ dàng thêm tính năng mới
Muốn thêm tính năng "Tạo ảnh"?
1.  Tạo folder `skills/image_gen_skill/`.
2.  Viết prompt cho DALL-E trong `templates/`.
3.  Thêm dòng `self.add_step(ImageGenSkill())` vào Workflow.
-> Xong! Không ảnh hưởng đến các bước cũ.

### Dễ dàng thay đổi Logic (Hot-swap)
Muốn thay đổi cách viết từ "Văn xuôi" sang "Thơ lục bát"?
1.  Chỉ cần tạo file `templates/luc_bat.txt`.
2.  Chạy workflow với tham số `--format luc_bat`.
-> Code không đổi, nhưng hành vi thay đổi hoàn toàn.

---

## 5. Kết luận
Mô hình **Workflow & Skills** này biến việc phát triển AI từ "Code một phần mềm phức tạp" thành "Lắp ghép các khối Lego đơn giản".
*   **Nhanh hơn**: Tái sử dụng Skill cũ.
*   **An toàn hơn**: Lỗi ở Skill này không làm sập Skill kia.
*   **Dễ dùng hơn**: Người không biết code vẫn có thể tối ưu AI bằng cách sửa file text.
