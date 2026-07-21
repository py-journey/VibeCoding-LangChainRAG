"""
Embedding 模型模块
使用 BAAI/bge-small-zh-v1.5 模型进行文本向量化（约 95MB，中文语义效果优秀）
备选大模型：BAAI/bge-large-zh-v1.5（约 1.3GB，效果更好但下载慢）
"""
import os

from langchain_community.embeddings import HuggingFaceEmbeddings

from ..core.config import settings

# 全局单例：Embedding 模型只加载一次
_embedding_model: HuggingFaceEmbeddings | None = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """
    获取 Embedding 模型实例（懒加载单例）
    首次调用时会下载模型，后续调用直接返回已加载的实例
    """
    global _embedding_model
    if _embedding_model is None:
        print(f"[INFO] 加载 Embedding 模型: {settings.EMBEDDING_MODEL} ...")
        _embedding_model = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={
                "normalize_embeddings": True,  # 归一化向量，提高检索精度
                "batch_size": 32,
            },
        )
        print(f"[OK] Embedding 模型加载完成")
    return _embedding_model
