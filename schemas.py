from typing import List, Optional
from pydantic import BaseModel, Field


# ==========================================
# 1. INPUT SCHEMAS (Dữ liệu người dùng gửi lên API)
# ==========================================
class ChatRequest(BaseModel):
    session_id: str = Field(
        ..., 
        description="Mã định danh phiên chat (ví dụ: user_123 hoặc sĐT khách)",
        min_length=1
    )
    message: str = Field(
        ..., 
        description="Tin nhắn người dùng nhập vào",
        min_length=1
    )


# ==========================================
# 2. AI EXTRACTED SCHEMAS (Định dạng ép Gemini trả về)
# ==========================================
class OrderItemSchema(BaseModel):
    item_name: str = Field(..., description="Tên món ăn/sản phẩm")
    quantity: int = Field(default=1, description="Số lượng đặt (mặc định là 1)")
    size: Optional[str] = Field(None, description="Size sản phẩm nếu khách có đề cập (ví dụ: S, M, L, XL)")


class AIResponseSchema(BaseModel):
    is_order_related: bool = Field(
        ..., 
        description="True nếu tin nhắn liên quan đến đặt hàng/mua sắm. False nếu là tin nhắn rác, chào hỏi, hỏi linh tinh."
    )
    reply_to_user: str = Field(
        ..., 
        description="Câu phản hồi lịch sự, tự nhiên gửi lại cho khách hàng."
    )
    extracted_items: List[OrderItemSchema] = Field(
        default=[], 
        description="Danh sách các món bóc tách được (rỗng nếu không có món nào hoặc tin nhắn chưa đủ thông tin)."
    )


# ==========================================
# 3. OUTPUT SCHEMAS (Dữ liệu API trả về cho Frontend/Client)
# ==========================================
class ChatResponse(BaseModel):
    session_id: str
    reply: str
    extracted_orders: List[OrderItemSchema]