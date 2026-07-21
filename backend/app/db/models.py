"""
数据模型定义（SQLAlchemy ORM）
包含：用户表、会话表、消息表、文档表
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship

from .database import Base

import enum


# ──── 枚举类型 ────

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"


class MessageRole(str, enum.Enum):
    HUMAN = "human"      # 用户消息
    AI = "ai"            # AI 回答
    SYSTEM = "system"    # 系统提示（可选）


class DocStatus(str, enum.Enum):
    PROCESSING = "processing"  # 处理中
    READY = "ready"            # 已就绪
    ERROR = "error"            # 处理失败


# ──── 用户表 ────

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), default=UserRole.USER, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"


# ──── 会话表 ────

class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), default="新对话")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="sessions")
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan",
                            order_by="Message.created_at")

    def __repr__(self):
        return f"<Session(id={self.id}, title='{self.title}')>"


# ──── 消息表 ────

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(SAEnum(MessageRole), nullable=False)
    content = Column(Text, nullable=False)
    # 引用来源（JSON 字符串，存储从知识库检索到的片段）
    citations = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    session = relationship("Session", back_populates="messages")

    def __repr__(self):
        return f"<Message(id={self.id}, role='{self.role}')>"


# ──── 文档表（知识库）────

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(500), nullable=False)          # 原始文件名
    file_path = Column(String(1000), nullable=False)        # 服务器存储路径
    file_type = Column(String(20), nullable=False)           # pdf / txt / md / csv / docx
    file_size = Column(Integer, nullable=False)              # 文件大小（字节）
    status = Column(SAEnum(DocStatus), default=DocStatus.PROCESSING, nullable=False)
    chunk_count = Column(Integer, default=0)                 # 切片数量
    error_message = Column(Text, nullable=True)              # 处理失败时的错误信息
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.filename}', status='{self.status}')>"
