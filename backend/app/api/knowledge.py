"""
知识库管理 API（仅管理员可访问）
功能：文档上传、列表查询、删除、知识库统计
"""
import os
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import settings
from ..core.deps import get_admin_user
from ..db.database import get_db
from ..db.models import User, Document, DocStatus
from ..rag.loader import load_document
from ..rag.splitter import split_documents
from ..rag.vectorstore import add_documents, delete_by_document_ids, get_document_count

router = APIRouter(prefix="/api/v1/knowledge", tags=["知识库管理"])

# 允许上传的文件类型
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".md", ".txt", ".csv"}


# ──── 响应模型 ────

class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    status: str
    chunk_count: int
    error_message: str | None
    uploaded_at: datetime

    class Config:
        from_attributes = True


class KnowledgeStats(BaseModel):
    document_count: int        # 数据库中的文档数
    chunk_count: int           # 向量库中的切片总数


# ──── 上传文档 ────

@router.post("/upload", response_model=DocumentResponse, summary="上传文档")
async def upload_document(
    file: UploadFile = File(...),
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    上传知识库文档，管理员操作。
    流程：保存文件 → 解析 → 切片 → 向量化 → 存入 ChromaDB
    """
    # 0. 校验文件类型
    _, ext = os.path.splitext(file.filename or "")
    ext = ext.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件类型: {ext}，仅支持 {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # 1. 保存文件到磁盘
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    save_path = os.path.join(settings.UPLOAD_DIR, unique_name)

    content = await file.read()
    file_size = len(content)
    with open(save_path, "wb") as f:
        f.write(content)

    # 2. 创建数据库记录（状态：处理中）
    doc = Document(
        filename=file.filename,
        file_path=save_path,
        file_type=ext.lstrip("."),
        file_size=file_size,
        status=DocStatus.PROCESSING,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    # 3. 解析文档 → 切片 → 向量化
    try:
        # 加载文档
        raw_docs = load_document(save_path)
        if not raw_docs:
            raise ValueError("文档内容为空")

        # 为每个 Document 添加源文件元信息
        for d in raw_docs:
            d.metadata["doc_id"] = str(doc.id)
            d.metadata["filename"] = file.filename
            d.metadata["source"] = file.filename

        # 切片
        chunks = split_documents(raw_docs)
        if not chunks:
            raise ValueError("文档切片后为空")

        # 存入向量库
        chunk_count = add_documents(chunks)

        # 更新数据库记录
        doc.status = DocStatus.READY
        doc.chunk_count = chunk_count
        doc.error_message = None

    except Exception as e:
        doc.status = DocStatus.ERROR
        doc.error_message = str(e)
        # 出错时清理文件
        if os.path.exists(save_path):
            os.remove(save_path)

    await db.commit()
    await db.refresh(doc)
    return doc


# ──── 文档列表 ────

@router.get("/documents", response_model=list[DocumentResponse], summary="文档列表")
async def list_documents(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    获取所有已上传的文档列表（按上传时间倒序）
    """
    result = await db.execute(
        select(Document).order_by(Document.uploaded_at.desc())
    )
    return result.scalars().all()


# ──── 删除文档 ────

@router.delete("/documents/{doc_id}", summary="删除文档")
async def delete_document(
    doc_id: int,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    删除指定文档，同时删除本地文件和向量库中的对应数据
    """
    # 查找文档
    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalar_one_or_none()
    if doc is None:
        raise HTTPException(status_code=404, detail="文档不存在")

    # 删除本地文件
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)

    # 删除向量库中的切片
    deleted_chunks = delete_by_document_ids([str(doc.id)])

    # 删除数据库记录
    await db.delete(doc)
    await db.commit()

    return {
        "message": f"文档已删除",
        "filename": doc.filename,
        "deleted_chunks": deleted_chunks,
    }


# ──── 知识库统计 ────

@router.get("/stats", response_model=KnowledgeStats, summary="知识库统计")
async def knowledge_stats(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    获取知识库统计信息
    """
    # 数据库中的文档总数
    result = await db.execute(select(func.count(Document.id)))
    doc_count = result.scalar() or 0

    # 向量库中的切片总数
    chunk_count = get_document_count()

    return KnowledgeStats(
        document_count=doc_count,
        chunk_count=chunk_count,
    )
