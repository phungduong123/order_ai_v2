from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# 1. Khởi tạo đường dẫn Database SQLite (nó sẽ tự tạo file 'app.db' ở thư mục gốc)
DATABASE_URL = "sqlite:///./app.db"

# 2. Tạo Engine giao tiếp với Database
# check_same_thread=False chỉ dùng riêng cho SQLite khi chạy với FastAPI
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# 3. Tạo SessionLocal để quản lý các phiên đóng/mở kết nối DB
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Class Base để các Model (Bảng) kế thừa
Base = declarative_base()


# ==========================================
# THIẾT KẾ BẢNG 1: Lịch sử trò chuyện (conversations)
# ==========================================
class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)  # Định danh phiên chat của từng khách
    role = Column(String)                    # 'user' (khách) hoặc 'model' (AI)
    content = Column(Text)                   # Nội dung tin nhắn
    created_at = Column(DateTime, default=datetime.utcnow)


# ==========================================
# THIẾT KẾ BẢNG 2: Đơn hàng đã bóc tách (orders)
# ==========================================
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)  # Thuộc phiên chat nào
    item_name = Column(String, nullable=False) # Tên sản phẩm
    quantity = Column(Integer, default=1)     # Số lượng
    size = Column(String, nullable=True)      # Size (nếu có)
    created_at = Column(DateTime, default=datetime.utcnow)


# Hàm tiện ích giúp khởi tạo tất cả các bảng vào file app.db
def init_db():
    Base.metadata.create_all(bind=engine)


# Hàm tiện ích (Dependency) cấp kết nối DB cho FastAPI và tự động đóng kết nối khi xong
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()