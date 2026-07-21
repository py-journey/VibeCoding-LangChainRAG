"""
RAG 问答 API（流式 SSE 响应 + 会话持久化）
"""
import json
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.deps import get_current_user
from ..db.database import get_db
from ..db.models import User, Session, Message, MessageRole
from ..rag.chain import rag_qa_stream

router = APIRouter(prefix="/api/v1/chat", tags=["问答"])


# ──── 请求模型 ────

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000, description="用户问题")
    session_id: Optional[int] = Field(None, description="会话 ID（可选，不传则创建新会话）")
    history: Optional[List[dict]] = Field(
        default=None,
        description="对话历史，格式：[{role: 'human'|'ai', content: '...'}]",
    )


# ──── 流式问答接口 ────

@router.post("/ask", summary="知识库问答（流式）")
async def ask(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    向知识库提问，返回 SSE 流式响应。
    如果提供了 session_id，将自动保存问答记录到数据库。
    """

    # 处理会话：如果没有 session_id，自动创建新会话
    session_id = req.session_id
    if session_id is None:
        # 自动创建新会话（标题用问题截断）
        title = req.question[:30] + ("..." if len(req.question) > 30 else "")
        session = Session(user_id=current_user.id, title=title)
        db.add(session)
        await db.commit()
        await db.refresh(session)
        session_id = session.id
    else:
        # 验证会话属于当前用户
        result = await db.execute(
            select(Session).where(
                Session.id == session_id,
                Session.user_id == current_user.id,
            )
        )
        session = result.scalar_one_or_none()
        if session is None:
            raise HTTPException(status_code=404, detail="会话不存在")

    # 保存用户消息
    user_msg = Message(
        session_id=session_id,
        role=MessageRole.HUMAN,
        content=req.question,
    )
    db.add(user_msg)
    await db.commit()

    async def event_generator():
        """SSE 事件生成器"""
        full_answer = ""
        citations_json = None

        try:
            async for chunk in rag_qa_stream(
                question=req.question,
                chat_history=req.history,
            ):
                event_type = chunk.get("type")

                if event_type == "citations":
                    citations_json = json.dumps(chunk["data"], ensure_ascii=False)
                    yield f"event: citations\ndata: {citations_json}\n\n"

                elif event_type == "answer":
                    full_answer += chunk["content"]
                    yield f"event: answer\ndata: {json.dumps({'content': chunk['content']}, ensure_ascii=False)}\n\n"

                elif event_type == "done":
                    yield f"event: done\ndata: {json.dumps({'message': '回答完成', 'session_id': session_id}, ensure_ascii=False)}\n\n"

                elif event_type == "error":
                    yield f"event: error\ndata: {json.dumps({'message': chunk['message']}, ensure_ascii=False)}\n\n"

            # 保存 AI 回答到数据库
            if full_answer:
                ai_msg = Message(
                    session_id=session_id,
                    role=MessageRole.AI,
                    content=full_answer,
                    citations=citations_json,
                )
                db.add(ai_msg)

                # 更新会话时间
                result = await db.execute(select(Session).where(Session.id == session_id))
                session_obj = result.scalar_one_or_none()
                if session_obj:
                    session_obj.updated_at = datetime.utcnow()

                await db.commit()

        except Exception as e:
            # 出错时也保存已有内容
            if full_answer:
                ai_msg = Message(
                    session_id=session_id,
                    role=MessageRole.AI,
                    content=full_answer + f"\n\n[错误: {str(e)}]",
                    citations=citations_json,
                )
                db.add(ai_msg)
            await db.commit()
            yield f"event: error\ndata: {json.dumps({'message': str(e)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
