# Hệ Thống Kiểm Soát Chất Lượng (Quality Control - QC) cho AI Factory

**Ý tưởng gốc (User):** Quy trình sản xuất Cốc Gốm -> Quy trình AI Copywriting.
**Mục tiêu**: Đảm bảo chất lượng đầu ra đồng nhất, giảm thiểu lỗi (hallucination) và tăng độ tin cậy.

## 1. Mô hình "Sản xuất Cốc Gốm" vs "AI Factory"

| Giai đoạn (Cốc Gốm) | Giai đoạn (AI Copywriting) | Loại Check (QC) | Skill đề xuất |
| :--- | :--- | :--- | :--- |
| **1. Nguyên liệu** (Đất, Men) | Input (Prompt, Files, Brand Data) | **Input QC**: Đủ thông tin chưa? File có lỗi không? Brand Voice đã nạp đủ chưa? | `InputAuditSkill` |
| **2. Tạo hình thô** (Cốc mộc) | Dàn ý (Outline) & Ý tưởng (Key Idea) | **Process QC**: Logic bài viết ổn không? Có đi lạc đề so với Prompt không? | `OutlineChekSkill` |
| **3. Tráng men & Nung** | Viết nháp (Drafting) & Mài giũa (Polishing) | **Voice QC**: Giọng văn có đúng Brand không? Có từ cấm kỵ không? | `VoiceComplianceSkill` |
| **4. Kiểm tra thành phẩm** | Bài viết hoàn chỉnh (Final Post) | **Output QC**: Bài viết có hấp dẫn (Viral) không? Có lỗi chính tả/logic không? | `CritiqueSkill` (Đã có) |

---

## 2. Các Loại "Check" (Skills mới cần xây dựng)

### A. Input Check (`InputAuditSkill`)
*   **Vị trí**: Ngay sau `FileLoaderSkill`.
*   **Nhiệm vụ**:
    *   Kiểm tra xem User có cung cấp đủ thông tin không? (Ví dụ: Muốn viết bài bán hàng mà không đưa giá/tính năng -> Cảnh báo).
    *   Kiểm tra File đính kèm có đọc được không?
    *   Kiểm tra `Brand Profile` có bị lỗi cấu trúc (null/undefined) không?
*   **Hành động**: Nếu thiếu -> Dừng workflow & Yêu cầu bổ sung.

### B. Process Check (`OutlineCheckSkill`) - *Quan trọng nhất*
*   **Vị trí**: Sau `InsightMinerSkill` và trước `DraftingSkill`.
*   **Nhiệm vụ**:
    *   AI sẽ tạo ra một Dàn ý (Outline) trước.
    *   Skill này sẽ đóng vai trò "Editor-in-Chief" để duyệt dàn ý.
    *   Tiêu chí: Logic chặt chẽ, Insight đủ sâu chưa?
*   **Hành động**: Nếu dàn ý dở -> Yêu cầu `InsightMiner` làm lại (Loop). Hoặc tự sửa dàn ý.

### C. Output Check (`FinalAuditSkill`) - Nâng cấp của `CritiqueSkill`
*   **Vị trí**: Cuối cùng (Sau `PolishingSkill`).
*   **Nhiệm vụ**:
    *   Chấm điểm Viral.
    *   **Brand Safety**: Kiểm tra xem bài viết có vi phạm nguyên tắc thương hiệu không (Ví dụ: Brand NMMG cấm dùng từ "giảm giá sốc").
*   **Hành động**: Nếu điểm thấp (< 7.0) -> Tự động kích hoạt `PolishingSkill` viết lại lần 2.

---

## 3. Workflow Tích hợp (Cơ chế Song song và Tuần tự)

Các Check này sẽ là **Skills nằm trong Workflow tuần tự** (Sequential Workflow), nhưng có cơ chế **Rẽ nhánh (Conditional Logic)**.

### Sơ đồ Workflow Nâng cao (Looping Workflow):

```mermaid
graph TD
    A[Start] --> B(InputAuditSkill)
    B -- Thiếu info --> C[Stop & Ask User]
    B -- OK --> D[Idea/Insight]
    D --> E(OutlineCheckSkill)
    E -- Dở --> D[Làm lại Insight]
    E -- OK --> F[Drafting]
    F --> G[Polishing]
    G --> H(FinalAuditSkill)
    H -- Điểm thấp/Lệch Voice --> G[Viết lại]
    H -- Điểm cao --> I[End]
```

## 4. Kết luận
*   **Có phải là Skills không?**: CHẮC CHẮN CÓ. Chúng là các AI Agent đóng vai trò "Thanh tra" (Validator).
*   **Nằm trong Workflow?**: Có, chúng là các chốt chặn (Checkpoints) bắt buộc phải đi qua.
*   **Tách biệt hay Song song?**: Nên để Tuần tự (Sequential) trong giai đoạn đầu để dễ kiểm soát. Nếu chạy Song song (Parallel), ta cần một mô hình phức tạp hơn (Supervisor Agent) để tổng hợp ý kiến, điều này sẽ làm tăng độ phức tạp không cần thiết cho MVP hiện tại.
