import os
from typing import List
from dotenv import load_dotenv
from google import genai
from google.genai import types

from schemas import AIResponseSchema
from database import Conversation

# 1. Load biến môi trường từ file .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("KHÔNG TÌM THẤY GEMINI_API_KEY TRONG FILE .env!")

# 2. Khởi tạo Gemini Client
client = genai.Client(api_key=API_KEY)


def process_chat_with_ai(current_message: str, history: List[Conversation]) -> AIResponseSchema:
    """
    Hàm xử lý gửi tin nhắn hiện tại kèm Lịch sử chat lên Gemini
    và trả về dữ liệu chuẩn hoá Pydantic.
    """
    
    # --- DỰNG NGỮ CẢNH TỪ LỊCH SỬ CHAT CHO AI ĐỌC NẾU CÓ ---
    formatted_history = ""
    if history:
        formatted_history = "--- LỊCH SỬ TRÒ CHUYỆN TRƯỚC ĐÓ ---\n"
        for msg in history:
            role_label = "Khách hàng" if msg.role == "user" else "Tư vấn viên (AI)"
            formatted_history += f"{role_label}: {msg.content}\n"
        formatted_history += "-----------------------------------\n"

    # --- DỰNG PROMPT CHUYÊN NGHIỆP ---
    system_instruction = """
    Bạn là một trợ lý bán hàng AI chuyên nghiệp, thân thiện của cửa hàng.
    Nhiệm vụ của bạn:
    1. Đọc tin nhắn mới nhất của khách hàng (và tham khảo lịch sử chat nếu có).
    2. Xác định xem tin nhắn có liên quan đến việc đặt hàng / mua sắm / hỏi sản phẩm hay không (is_order_related).
    3. Đưa ra câu trả lời tự nhiên, lịch sự (reply_to_user). Nếu thiếu thông tin (như size, số lượng), hãy hỏi khéo khách trong câu trả lời.
    4. Bóc tách danh sách món hàng khách muốn đặt (extracted_items). Nếu khách chưa chốt món hoặc hỏi linh tinh, để danh sách này rỗng [].
    """

    user_prompt = f"""
{formatted_history}
Tin nhắn MỚI NHẤT của khách hàng: "{current_message}"

Hãy phân tích và trả về đúng định dạng JSON được yêu cầu.
"""

    # --- GỌI GEMINI API VỚI STRUCTURE OUTPUT ---
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=AIResponseSchema,  # Ép kiểu dữ liệu bằng Pydantic
            temperature=0.2,                   # Độ sáng tạo thấp để bóc tách chính xác
        ),
    )

    # Gemini sẽ tự động validate và trả về chuỗi JSON khớp 100% với AIResponseSchema
    # Dùng .model_validate_json để chuyển từ JSON string thành Object Python
    result = AIResponseSchema.model_validate_json(response.text)
    return result