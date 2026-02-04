## AI4IELTS – Hệ thống hỗ trợ chấm và luyện kỹ năng Writing Task 2

AI4IELTS là một dự án tốt nghiệp xây dựng **nền tảng chấm điểm và gợi ý cải thiện bài viết IELTS Writing Task 2** dựa trên trí tuệ nhân tạo (AI) và các kỹ thuật Xử lý Ngôn ngữ Tự Nhiên (NLP).

### 1. Mục tiêu dự án

- **Tự động chấm điểm bài viết IELTS Writing Task 2** theo các tiêu chí chính thức (Task Response, Coherence & Cohesion, Lexical Resource, Grammatical Range & Accuracy, Overall Band).
- **Phân tích, phát hiện lỗi ngữ pháp và diễn đạt** trong bài viết tiếng Anh.
- **Đề xuất cách cải thiện câu/đoạn văn**, giúp người học nâng band điểm một cách có định hướng.
- Cung cấp **giao diện web trực quan, dễ dùng** cho người học, giáo viên và nhà phát triển tích hợp.

### 2. Kiến trúc hệ thống

Dự án được chia thành ba thành phần chính:

- `ai4ielts-ai-service`:

  - Chứa **mô hình học máy / deep learning** để chấm điểm tổng quát và từng tiêu chí.
  - Bao gồm các module:
    - `ml/`: tải và suy luận mô hình chấm điểm.
    - `nlp/`: xử lý văn bản, trích xuất đặc trưng, phân tích ngữ pháp, sinh phản hồi.
    - `rag/`: tích hợp mô hình ngôn ngữ lớn (LLM) và truy xuất tri thức (RAG) dựa trên tài liệu hướng dẫn IELTS.
    - `api/`: định nghĩa các REST API để nhận bài viết và trả về kết quả chấm điểm/feedback.

- `ai4ielts-backend`:

  - **Lớp backend trung gian** (gateway/API server) kết nối giữa frontend và `ai4ielts-ai-service`.
  - Quản lý request từ client, xác thực, logging, và tích hợp với các dịch vụ khác (nếu cần).

- `ai4ielts-frontend`:
  - **Ứng dụng web (Vue 3 + Vite)** cho người dùng cuối.
  - Cho phép nhập bài viết, chọn đề bài, xem điểm số, biểu đồ, feedback theo từng tiêu chí, gợi ý sửa câu/đoạn, v.v.

### 3. Dữ liệu & mô hình

- Thư mục `data/` chứa:
  - **Bộ dữ liệu IELTS Writing Task 2** từ nhiều nguồn (HuggingFace, Kaggle, v.v.).
  - Các phiên bản dữ liệu đã được **tiền xử lý, chuẩn hóa, tách train/val**, và các file dùng cho huấn luyện mô hình overall/criteria.
- Các script trong `ai4ielts-ai-service/scripts/` hỗ trợ:
  - Chuẩn bị dữ liệu (tiền xử lý, tách tập train/val/test).
  - Huấn luyện mô hình chấm điểm tổng quan và theo từng tiêu chí.
  - Đánh giá mô hình và suy luận trên dữ liệu mới.

### 4. Tính năng chính

- **Chấm điểm tổng quan (Overall Band)** cho bài viết Task 2.
- **Chấm điểm theo từng tiêu chí** (Task Response, Coherence & Cohesion, Lexical Resource, Grammatical Range & Accuracy).
- **Phân tích và highlight lỗi ngữ pháp**, gợi ý cách sửa.
- **Đề xuất cải thiện đoạn văn** để đạt band mục tiêu (ví dụ từ 6.0 lên 7.0).
- **Giao diện trực quan**, hiển thị:
  - Điểm tổng và điểm từng tiêu chí.
  - Biểu đồ so sánh điểm hiện tại và mục tiêu.
  - Danh sách lỗi & gợi ý sửa.

### 5. Cách chạy dự án (tổng quan)

- **Chạy toàn bộ hệ thống bằng Docker**: sử dụng `docker-compose.yml` trong thư mục `ai4ielts-ai-service/` (và cấu hình tương ứng cho backend/frontend).
- Hoặc **chạy từng phần riêng**:
  - Backend AI: `ai4ielts-ai-service/` (FastAPI + mô hình AI).
  - Backend API: `ai4ielts-backend/`.
  - Frontend: `ai4ielts-frontend/` (Vue 3 + Vite).

Chi tiết cách cài đặt, cấu hình và chạy thử được mô tả trong các file `README.md` hoặc `QUICKSTART.md` bên trong từng thư mục con (`ai4ielts-ai-service`, `ai4ielts-frontend`, `ai4ielts-backend`) và thư mục `docs/`.
