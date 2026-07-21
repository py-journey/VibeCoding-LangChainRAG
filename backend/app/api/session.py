"""
会话管理 API
功能：创建会话、列表、删除、重命名、获取消息历史
"""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.deps import get_current_user
from ..db.database import get_db
from ..db.models import User, Session, Message, MessageRole

router = APIRouter(prefix="/api/v1/sessions", tags=["会话管理"])


# ──── 请求/响应模型 ────

class SessionCreate(BaseModel):
    title: str = Field(default="新对话", max_length=200)


class SessionRename(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class SessionResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    citations: str | None
    created_at: datetime

    class Config:
        from_attributes = True


# ──── 辅助函数 ────

async def _count_messages(db: AsyncSession, session_id: int) -> int:
    """统计会话的消息数量"""
    result = await db.execute(
        select(func.count(Message.id)).where(Message.session_id == session_id)
    )
    return result.scalar() or 0


async def _verify_session_owner(db: AsyncSession, session_id: int, user_id: int) -> Session:
    """验证会话存在且属于当前用户，返回会话对象"""
    result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == user_id,
        )
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return session


# ──── 创建会话 ────

@router.post("", response_model=SessionResponse, summary="创建新会话")
async def create_session(
    req: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """为当前用户创建一个新会话"""
    session = Session(
        user_id=current_user.id,
        title=req.title,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)

    return SessionResponse(
        id=session.id,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at,
        message_count=0,
    )


# ──── 会话列表 ────

@router.get("", response_model=list[SessionResponse], summary="获取会话列表")
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户的所有会话（按更新时间倒序）"""
    result = await db.execute(
        select(Session)
        .where(Session.user_id == current_user.id)
        .order_by(Session.updated_at.desc())
    )
    sessions = result.scalars().all()

    # 逐个统计消息数量（避免 lazy loading greenlet 问题）
    response = []
    for s in sessions:
        count = await _count_messages(db, s.id)
        response.append(SessionResponse(
            id=s.id,
            title=s.title,
            created_at=s.created_at,
            updated_at=s.updated_at,
            message_count=count,
        ))
    return response


# ──── 会话详情（含消息列表）────

@router.get("/{session_id}/messages", response_model=list[MessageResponse], summary="获取会话消息")
async def get_messages(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取指定会话的所有消息（需为该会话的拥有者）"""
    # 校验会话属于当前用户
    await _verify_session_owner(db, session_id, current_user.id)

    # 单独查询消息（避免 lazy loading）
    result = await db.execute(
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at.asc())
    )
    messages = result.scalars().all()

    return [
        MessageResponse(
            id=m.id,
            role=m.role.value,
            content=m.content,
            citations=m.citations,
            created_at=m.created_at,
        )
        for m in messages
    ]


# ──── 删除会话 ────

@router.delete("/{session_id}", summary="删除会话")
async def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除指定会话及其所有消息"""
    session = await _verify_session_owner(db, session_id, current_user.id)
    await db.delete(session)
    await db.commit()

    return {"message": "会话已删除"}


# ──── 重命名会话 ────

@router.put("/{session_id}/rename", response_model=SessionResponse, summary="重命名会话")
async def rename_session(
    session_id: int,
    req: SessionRename,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """重命名指定会话"""
    session = await _verify_session_owner(db, session_id, current_user.id)
    session.title = req.title
    session.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(session)

    count = await _count_messages(db, session.id)
    return SessionResponse(
        id=session.id,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at,
        message_count=count,
    )
