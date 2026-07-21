"""
向量数据库模块 (ChromaDB)
负责：向量存储、相似度检索、文档删除
"""
from typing import List, Tuple

from langchain_chroma import Chroma
from langchain_core.documents import Document

from ..core.config import settings
from .embeddings import get_embeddings

# 全局单例：ChromaDB 集合只创建一次
_vectorstore: Chroma | None = None

# Collection 名称
COLLECTION_NAME = "ecommerce_knowledge"


def _get_vectorstore() -> Chroma:
    """获取 ChromaDB 实例（懒加载）"""
    global _vectorstore
    if _vectorstore is None:
        embeddings = get_embeddings()
        _vectorstore = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=settings.CHROMA_PERSIST_DIR,
        )
        print(f"[OK] ChromaDB 已连接: {settings.CHROMA_PERSIST_DIR}")
    return _vectorstore


def add_documents(documents: List[Document]) -> int:
    """
    将文档切片添加到向量数据库
    返回添加的切片数量
    """
    if not documents:
        return 0
    store = _get_vectorstore()
    store.add_documents(documents)
    return len(documents)


def search_similar(query: str, top_k: int = None) -> List[Tuple[Document, float]]:
    """
    相似度搜索
    返回 (Document, score) 元组列表，按相似度从高到低排序
    """
    if top_k is None:
        top_k = settings.RETRIEVAL_TOP_K
    store = _get_vectorstore()
    return store.similarity_search_with_score(query, k=top_k)


def delete_by_document_ids(doc_ids: List[str]) -> int:
    """
    根据文档 ID 删除向量（doc_id 对应 Document.metadata 中的 "doc_id" 字段）
    返回删除的向量数量
    """
    if not doc_ids:
        return 0
    store = _get_vectorstore()
    collection = store._collection

    # 查询所有匹配的向量 ID
    all_ids = []
    for doc_id in doc_ids:
        results = collection.get(where={"doc_id": doc_id})
        all_ids.extend(results["ids"])

    if all_ids:
        collection.delete(ids=all_ids)

    return len(all_ids)


def get_document_count() -> int:
    """获取知识库中的切片总数"""
    store = _get_vectorstore()
    return store._collection.count()
