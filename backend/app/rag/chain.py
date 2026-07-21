"""
RAG 问答链模块
编排：检索 → 构建 Prompt → LLM 流式生成 → 返回回答 + 引用
"""
from datetime import datetime
from typing import AsyncIterator, List, Dict, Any

from langchain_core.documents import Document
from openai import AsyncOpenAI

from ..core.config import settings
from .vectorstore import search_similar
from .prompts import (
    SYSTEM_PROMPT,
    QA_PROMPT,
    QA_PROMPT_NO_HISTORY,
    format_context,
    format_chat_history,
)

# DeepSeek 客户端（兼容 OpenAI SDK）
_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    """获取 DeepSeek 客户端（懒加载单例）"""
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=settings.DEEPSEEK_API_KEY,
            base_url=settings.DEEPSEEK_BASE_URL,
        )
    return _client


def _build_prompt(
    question: str,
    documents: List[Document],
    chat_history: List[Dict[str, str]] | None = None,
) -> str:
    """
    构建完整的 Prompt
    """
    # 格式化知识库上下文
    context = format_context(documents)
    system_part = SYSTEM_PROMPT.format(
        context=context,
        current_time=datetime.now().strftime("%Y年%m月%d日 %H:%M"),
    )

    # 拼接最终提示词
    if chat_history:
        history_text = format_chat_history(chat_history)
        prompt = QA_PROMPT.format(
            system_prompt=system_part,
            chat_history=history_text,
            question=question,
        )
    else:
        prompt = QA_PROMPT_NO_HISTORY.format(
            system_prompt=system_part,
            question=question,
        )

    return prompt


def _build_citations(documents: List[Document]) -> List[Dict[str, Any]]:
    """
    构建引用来源列表（返回给前端展示）
    """
    citations = []
    for i, doc in enumerate(documents, 1):
        citations.append({
            "index": i,
            "content": doc.page_content[:200],  # 截取前200字
            "filename": doc.metadata.get("filename", "未知"),
            "score": round(doc.metadata.get("score", 0), 4) if "score" in doc.metadata else None,
        })
    return citations


async def rag_qa_stream(
    question: str,
    chat_history: List[Dict[str, str]] | None = None,
) -> AsyncIterator[Dict[str, Any]]:
    """
    RAG 问答流式接口

    Yields:
        {"type": "citations", "data": [...]}   - 引用来源
        {"type": "answer", "content": "..."}    - 回答内容片段（流式）
        {"type": "done"}                         - 完成标志
        {"type": "error", "message": "..."}     - 错误信息
    """
    try:
        # Step 1: 向量检索
        results = search_similar(question, top_k=settings.RETRIEVAL_TOP_K)

        # 分离 Document 和 score
        documents = []
        for doc, score in results:
            doc.metadata["score"] = score
            documents.append(doc)

        # Step 2: 返回引用来源
        citations = _build_citations(documents)
        yield {"type": "citations", "data": citations}

        # Step 3: 构建 Prompt
        prompt = _build_prompt(question, documents, chat_history)

        # Step 4: 调用 LLM 流式生成
        client = _get_client()
        stream = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2000,
            stream=True,
        )

        # Step 5: 逐块返回
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield {"type": "answer", "content": chunk.choices[0].delta.content}

        # Step 6: 完成
        yield {"type": "done"}

    except Exception as e:
        yield {"type": "error", "message": str(e)}
