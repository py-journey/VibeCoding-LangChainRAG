"""
RAG 系统 Prompt 模板
定义系统提示词和带引用的问答模板
"""

# ──── 系统 Prompt：定义 AI 角色和行为 ────

SYSTEM_PROMPT = """你是一个专业的电商商品知识库问答助手。你的职责是根据提供的商品信息，准确、详细地回答用户关于商品的问题。

请严格遵循以下规则：

1. **基于知识库回答**：始终基于下方提供的「参考知识库内容」来回答问题。如果知识库中没有相关信息，请明确告知用户「根据现有知识库，我无法回答这个问题」，不要编造信息。

2. **引用来源**：在回答中，必须使用 [来源X] 的格式标注你引用了哪个知识库片段。例如：「iPhone 15 Pro Max 起售价为 9999 元 [来源1]」。如果多个来源都提到了同一信息，都要标注。

3. **回答格式**：
   - 先给出直接、简洁的回答
   - 然后列出详细说明（如有必要）
   - 最后列出本次回答引用的所有来源

4. **多商品对比**：如果用户询问多款商品对比，请用表格形式展示对比信息。

5. **语气**：专业、友好，像一位经验丰富的电商客服。

---

{context}

---

当前时间：{current_time}
"""


# ──── 带历史对话的提示词 ────

QA_PROMPT = """{system_prompt}

## 对话历史
{chat_history}

## 用户问题
{question}

## 你的回答（请包含引用标注）："""


# ──── 无历史对话的提示词 ────

QA_PROMPT_NO_HISTORY = """{system_prompt}

## 用户问题
{question}

## 你的回答（请包含引用标注）："""


def format_context(docs: list) -> str:
    """
    将检索到的文档片段格式化为 Prompt 中的参考内容
    每个片段标注来源编号
    """
    if not docs:
        return "（知识库中暂无相关内容）"

    parts = []
    for i, doc in enumerate(docs, 1):
        content = doc.page_content.strip()
        filename = doc.metadata.get("filename", "未知文档")
        parts.append(f"[来源{i}] 文档: {filename}\n{content}\n")
    return "\n".join(parts)


def format_chat_history(messages: list) -> str:
    """
    将历史消息列表格式化为对话历史文本
    messages: [{"role": "human"|"ai", "content": "..."}]
    """
    if not messages:
        return "（这是对话的开始，没有历史消息）"

    lines = []
    for msg in messages[-10:]:  # 只保留最近 10 条
        role = "用户" if msg["role"] == "human" else "助手"
        lines.append(f"{role}: {msg['content']}")
    return "\n".join(lines)
