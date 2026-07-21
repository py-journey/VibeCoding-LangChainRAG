"""
文档加载器模块
根据文件类型选择合适的 LangChain Document Loader
支持：PDF、Word(docx)、Markdown、TXT、CSV
"""
import os
from typing import List

from langchain_core.documents import Document


def load_document(file_path: str) -> List[Document]:
    """
    根据文件扩展名选择对应的 Loader 加载文档
    返回 LangChain Document 对象列表
    """
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()

    if ext == ".pdf":
        return _load_pdf(file_path)
    elif ext == ".docx":
        return _load_docx(file_path)
    elif ext == ".md":
        return _load_markdown(file_path)
    elif ext == ".txt":
        return _load_txt(file_path)
    elif ext == ".csv":
        return _load_csv(file_path)
    else:
        raise ValueError(f"不支持的文件类型: {ext}")


def _load_pdf(file_path: str) -> List[Document]:
    """加载 PDF 文档"""
    from langchain_community.document_loaders import PyPDFLoader
    loader = PyPDFLoader(file_path)
    return loader.load()


def _load_docx(file_path: str) -> List[Document]:
    """加载 Word 文档"""
    from langchain_community.document_loaders import Docx2txtLoader
    loader = Docx2txtLoader(file_path)
    return loader.load()


def _load_markdown(file_path: str) -> List[Document]:
    """加载 Markdown 文档"""
    from langchain_community.document_loaders import UnstructuredMarkdownLoader
    loader = UnstructuredMarkdownLoader(file_path)
    return loader.load()


def _load_txt(file_path: str) -> List[Document]:
    """加载纯文本文件"""
    from langchain_community.document_loaders import TextLoader
    loader = TextLoader(file_path, encoding="utf-8")
    return loader.load()


def _load_csv(file_path: str) -> List[Document]:
    """加载 CSV 文件（每行作为一个 Document）"""
    from langchain_community.document_loaders import CSVLoader
    loader = CSVLoader(file_path, encoding="utf-8")
    return loader.load()
