"""
文档切片模块
使用 RecursiveCharacterTextSplitter 按语义边界切分文档
"""
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from ..core.config import settings


# 中文文本分割符优先级
CHINESE_SEPARATORS = [
    "\n\n",   # 段落
    "\n",     # 行
    "。",     # 中文句号
    "！",     # 感叹号
    "？",     # 问号
    "；",     # 分号
    "，",     # 逗号
    ".",      # 英文句号
    " ",      # 空格
    "",       # 字符级
]


def get_text_splitter() -> RecursiveCharacterTextSplitter:
    """
    获取文本分割器实例
    使用 CHUNK_SIZE 和 CHUNK_OVERLAP 配置参数
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,       # 每块最大 500 字符
        chunk_overlap=settings.CHUNK_OVERLAP, # 块之间重叠 50 字符
        separators=CHINESE_SEPARATORS,
        length_function=len,
        is_separator_regex=False,
    )


def split_documents(documents: List[Document]) -> List[Document]:
    """
    将文档列表切分成更小的片段
    保留原文档的 metadata（如文件名）
    返回切片后的 Document 列表
    """
    splitter = get_text_splitter()
    chunks = splitter.split_documents(documents)
    return chunks
