# 🤖 AI Order Chatbot with Database & State Management (v2)

> **Hệ thống Web API tư vấn bán hàng và bóc tách đơn hàng tự động sử dụng FastAPI, Gemini 2.5 Flash, SQLite Database và SQLAlchemy.**

Dự án này được phát triển nhằm giải quyết các hạn chế của một ứng dụng AI đơn lẻ (Stateless AI), chuyển đổi từ một bản thử nghiệm PoC thành một hệ thống Backend có tính tin cậy cao, có khả năng lưu trữ dữ liệu bền vững và duy trì ngữ cảnh trò chuyện với khách hàng.

---

## 🎯 Các Vấn Đề Hệ Thống Giải Quyết (Key Features)

* **Bộ nhớ & Duy trì Ngữ cảnh (Stateful Chat):** Quản lý `session_id` riêng biệt cho từng khách hàng. Tự động truy vấn lịch sử trò chuyện cũ từ Database để truyền vào Prompt của Gemini, giúp AI hiểu được các câu nói ngắt quãng (Ví dụ: Khách nói *"Cho mình 2 áo thun"* -> AI hỏi size -> Khách nhắn *"Size XL"* -> AI tự tổng hợp đúng món).
* **Lưu trữ Dữ liệu Bền vững (Persistence):** Sử dụng **SQLite** và **SQLAlchemy ORM** để tự động lưu vết lịch sử trò chuyện (`conversations`) và lưu trữ danh sách đơn hàng đã chốt (`orders`).
* **Định dạng Dữ liệu Đầu ra Chuẩn xác (Structured Output):** Ép mô hình Gemini trả về đúng định dạng Schema bằng `Pydantic`, tự động phân loại xem tin nhắn có liên quan đến việc mua hàng hay không (`is_order_related`).
* **Kiểm soát & Xử lý Lỗi (Validation & Error Handling):** 
  * Dùng Pydantic Validate dữ liệu rỗng ngay từ cửa ngõ API để tránh lãng phí Token AI.
  * Quản lý giao dịch Database với `db.rollback()` để đảm bảo tính toàn vẹn dữ liệu khi hệ thống gặp sự cố mạng.

---

## 🛠️ Công Nghệ Sử Dụng (Tech Stack)

* **Language:** Python 3.10+
* **Framework:** FastAPI, Uvicorn
* **AI Model:** Google Gemini 2.5 Flash (`google-genai` SDK)
* **Database & ORM:** SQLite, SQLAlchemy
* **Data Validation:** Pydantic v2
* **Version Control:** Git, GitHub

---

## 📁 Cấu Trúc Dự Án (Project Structure)

```text
order_ai_v2/
├── .env                  # Chứa API Key bảo mật (không push lên Git)
├── .gitignore            # Bỏ qua các file rác venv, db local, env
├── database.py           # Khởi tạo SQLite engine và định nghĩa ORM Models
├── schemas.py            # Định nghĩa các Pydantic Schemas (Input/Output/AI)
├── ai_services.py        # Module tương tác với Gemini API & xử lý Prompt History
├── main.py               # FastAPI Endpoints & Quản lý Database Transaction
└── requirements.txt      # Danh sách thư viện phụ thuộc