from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

import database
import schemas
import ai_services

# 1. Khởi tạo ứng dụng FastAPI
app = FastAPI(
    title="AI Order Chatbot API v2",
    description="Hệ thống Tư vấn Đặt hàng tích hợp Gemini AI, SQLite Database và Quản lý Lịch sử Chat",
    version="2.0.0"
)

# 2. Tự động tạo các Bảng Database khi khởi chạy ứng dụng
@app.on_event("startup")
def startup_event():
    database.init_db()


# ==========================================
# ENDPOINT CHÍNH: /chat (Xử lý tin nhắn & Đặt hàng)
# ==========================================
@app.post("/chat", response_model=schemas.ChatResponse)
def chat_endpoint(
    payload: schemas.ChatRequest, 
    db: Session = Depends(database.get_db)
):
    try:
        # --- 7.1. LẤY LỊCH SỬ CHAT TỪ DATABASE ---
        history = (
            db.query(database.Conversation)
            .filter(database.Conversation.session_id == payload.session_id)
            .order_by(database.Conversation.created_at.asc())
            .all()
        )

        # --- 7.2. GỌI GEMINI AI XỬ LÝ (KÈM LỊCH SỬ) ---
        ai_result = ai_services.process_chat_with_ai(
            current_message=payload.message,
            history=history
        )

        # --- 7.3. LƯU TIN NHẮN MỚI CỦA KHÁCH VÀO DATABASE ---
        user_msg = database.Conversation(
            session_id=payload.session_id,
            role="user",
            content=payload.message
        )
        db.add(user_msg)

        # --- 7.4. LƯU CÂU PHẢN HỒI CỦA AI VÀO DATABASE ---
        ai_msg = database.Conversation(
            session_id=payload.session_id,
            role="model",
            content=ai_result.reply_to_user
        )
        db.add(ai_msg)

        # --- 7.5. NẾU BÓC TÁCH ĐƯỢC ĐƠN HÀNG -> LƯU VÀO BẢNG ORDERS ---
        if ai_result.is_order_related and ai_result.extracted_items:
            for item in ai_result.extracted_items:
                new_order = database.Order(
                    session_id=payload.session_id,
                    item_name=item.item_name,
                    quantity=item.quantity,
                    size=item.size
                )
                db.add(new_order)

        # Lưu tất cả thay đổi vào Database thành một giao dịch (Transaction)
        db.commit()

        # --- 7.6. TRẢ KẾT QUẢ VỀ CHO KHÁCH HÀNG ---
        return schemas.ChatResponse(
            session_id=payload.session_id,
            reply=ai_result.reply_to_user,
            extracted_orders=ai_result.extracted_items
        )

    except Exception as e:
        db.rollback() # Nếu có lỗi xảy ra, hoàn tác mọi thay đổi trong DB để tránh rác dữ liệu
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi hệ thống Backend: {str(e)}"
        )


# ==========================================
# ENDPOINT PHỤ: /orders/{session_id} (Xem các đơn hàng đã chốt)
# ==========================================
@app.get("/orders/{session_id}", response_model=List[schemas.OrderItemSchema])
def get_user_orders(session_id: str, db: Session = Depends(database.get_db)):
    """
    API giúp tra cứu danh sách các đơn hàng đã bóc tách thành công của 1 khách hàng.
    """
    orders = (
        db.query(database.Order)
        .filter(database.Order.session_id == session_id)
        .all()
    )
    return orders