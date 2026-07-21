# CLAUDE.md — 电商 RAG 知识库问答系统

## 项目概述

基于 LangChain 框架开发的企业级 RAG（检索增强生成）知识库问答系统。针对电商平台商品信息进行智能问答，用户通过浏览器进行知识库管理与问答操作。

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| **前端** | React 18 + Ant Design 5 + TypeScript | 企业级 UI 组件库，聊天/管理界面 |
| **后端** | Python 3.11+ FastAPI | 异步高性能，自动 Swagger 文档 |
| **LLM** | DeepSeek API (deepseek-chat) | 便宜、中文能力强、兼容 OpenAI 格式 |
| **Embedding** | BAAI/bge-large-zh-v1.5 | 本地运行，中文语义理解 SOTA |
| **向量数据库** | ChromaDB | Python 原生，pip install 即用，本地持久化 |
| **关系数据库** | PostgreSQL（开发阶段可先用 SQLite） | 存储用户、会话、聊天记录 |
| **缓存** | Redis（可选加分项） | 向量检索缓存、会话缓存 |
| **框架** | LangChain + langchain-community + langchain-chroma | RAG 核心编排 |

## 核心功能需求

### 1. 知识库管理（仅管理员）
- 文档上传：支持 TXT、PDF、Word、Markdown、CSV
- 文档列表：查看、删除已上传文档
- 自动解析：LangChain Document Loader 解析不同格式
- 智能切片：LangChain Text Splitter 语义分块
- 向量化存储：切片 → Embedding → ChromaDB
- 知识库重建：删除文档后自动更新向量库

### 2. 知识库问答（所有用户）
- RAG 流程：用户问题 → Embedding → 向量检索 → Prompt 拼装 → LLM 生成
- 引用溯源：回答中标注引用的知识库片段，前端展示
- 流式输出 (SSE)：LLM 逐字生成，实时显示
- 对话记忆：同一会话内记住上下文

### 3. 多用户多会话管理
- 每用户可创建多个独立会话
- 会话历史持久化到数据库
- 不同时间登录可找回历史对话
- 支持会话重命名、删除

### 4. 用户系统
- 注册（用户名 + 密码，bcrypt 加密）
- 登录（JWT Token 鉴权）
- 修改密码
- 角色管理：admin / user
- 管理员初始账号：admin / 123456

### 5. 权限控制
- 仅 admin 角色可访问知识库管理页面
- 普通用户只能进行知识库问答
- JWT 中间件校验身份和角色

## 系统架构

```
浏览器 (React + Ant Design)
    │ HTTP/REST API + SSE
    ▼
FastAPI 后端
    ├── 用户模块 (注册/登录/JWT鉴权/角色管理)
    ├── 知识库模块 (文档CRUD/解析/切片/向量化)
    ├── RAG问答引擎 (LangChain编排/检索/生成/引用)
    └── 会话模块 (会话管理/历史记录)
    │
    ├── PostgreSQL (用户/会话/消息)
    ├── ChromaDB (知识库向量)
    └── DeepSeek API (LLM推理)
```

## RAG 问答流程

```
1. 用户输入问题
2. Query Rewriting（查询改写，优化检索）
3. Embedding 将问题转为向量
4. ChromaDB 向量相似度检索 Top-K 相关片段
5. Rerank 重排序（BAAI/bge-reranker-large）
6. Prompt 模板拼装（系统提示词 + 检索片段 + 历史对话 + 用户问题）
7. LLM 流式生成回答
8. 返回回答 + 引用片段列表
```

## 性能优化清单

| 优化项 | 方案 |
|--------|------|
| 流式输出 SSE | FastAPI StreamingResponse |
| Rerank 重排序 | BAAI/bge-reranker-large |
| 向量检索缓存 | Redis 缓存常见问题结果 |
| 数据库连接池 | SQLAlchemy Pool |
| 前端虚拟滚动 | react-window（长聊天列表） |
| 文档异步处理 | FastAPI BackgroundTasks |
| 查询改写 | LLM 预处理用户口语化问题 |

## 附加功能（可选加分项）

- 对话导出 PDF/Markdown
- 用户反馈 👍/👎
- 知识库内容搜索预览
- 系统操作日志
- Token 用量统计
- 深色模式

## 项目目录结构

```
langchain-rag-ecommerce/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py          # 注册/登录/修改密码
│   │   │   ├── knowledge.py     # 知识库管理（admin）
│   │   │   ├── chat.py          # RAG 问答接口（SSE）
│   │   │   ├── session.py       # 会话管理
│   │   │   └── user.py          # 用户管理
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py        # 配置（环境变量/数据库URL/API Key）
│   │   │   ├── security.py      # JWT 生成验证 / bcrypt 密码
│   │   │   └── deps.py          # FastAPI 依赖注入
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   ├── database.py      # SQLAlchemy 引擎/会话工厂
│   │   │   ├── models.py        # ORM 模型（User/Session/Message/Document）
│   │   │   └── crud.py          # 数据库操作封装
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── loader.py        # 文档加载器（PDF/Word/MD/TXT/CSV）
│   │   │   ├── splitter.py      # 文档切片（RecursiveCharacterTextSplitter）
│   │   │   ├── embeddings.py    # Embedding 模型封装
│   │   │   ├── vectorstore.py   # ChromaDB 操作封装
│   │   │   ├── retriever.py     # 检索（含 Rerank）
│   │   │   ├── chain.py         # LangChain RAG 链组装
│   │   │   └── prompts.py       # Prompt 模板
│   │   └── main.py              # FastAPI 入口 + CORS + 路由注册
│   ├── alembic/                 # 数据库迁移（可选）
│   ├── data/
│   │   ├── chromadb/            # 向量数据持久化
│   │   └── uploads/             # 上传文档存储
│   ├── requirements.txt
│   └── .env.example             # 环境变量模板
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Login.tsx        # 登录页
│   │   │   ├── Register.tsx     # 注册页
│   │   │   ├── Chat.tsx         # 主问答页（含会话列表）
│   │   │   ├── AdminKB.tsx      # 知识库管理页（管理员）
│   │   │   └── Profile.tsx      # 个人中心（修改密码）
│   │   ├── components/
│   │   │   ├── Layout.tsx       # 整体布局
│   │   │   ├── ChatWindow.tsx   # 聊天窗口
│   │   │   ├── MessageBubble.tsx# 消息气泡（含引用片段展示）
│   │   │   ├── SessionList.tsx  # 会话列表侧栏
│   │   │   ├── CitationCard.tsx # 引用片段卡片
│   │   │   └── DocumentUpload.tsx # 文档上传组件
│   │   ├── services/
│   │   │   ├── api.ts           # Axios 实例 + 拦截器
│   │   │   ├── auth.ts          # 认证 API
│   │   │   ├── chat.ts          # 问答 API（SSE）
│   │   │   ├── knowledge.ts     # 知识库 API
│   │   │   └── session.ts       # 会话 API
│   │   ├── store/
│   │   │   └── authStore.ts     # 状态管理（用户信息/JWT）
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## 开发阶段计划

### Phase 1：项目初始化 & 基础设施
- 初始化前端 (Vite + React + Ant Design) 和后端 (FastAPI) 项目
- 配置数据库连接（先 SQLite 开发）
- 定义数据模型 (User / Session / Message / Document)
- 实现用户注册登录 + JWT 鉴权
- 初始化管理员账号

### Phase 2：知识库管理（管理员）
- 文档上传接口 + 前端上传组件
- 文档解析（PDF/Word/MD/TXT/CSV Loader）
- 文档切片 + Embedding + ChromaDB 存储
- 文档列表/删除 + 向量库同步删除
- 知识库管理页面（仅 admin 可见）

### Phase 3：RAG 问答引擎
- Embedding 模型加载
- 向量检索 + Rerank
- LangChain RAG Chain 组装
- Prompt 模板设计（含引用格式要求）
- SSE 流式输出接口
- 引用片段提取与前端展示

### Phase 4：多用户多会话
- 会话 CRUD API
- 聊天记录持久化
- 会话历史恢复
- 前端会话列表 + 多会话切换
- 对话记忆上下文传递

### Phase 5：性能优化 & 附加功能
- Rerank 重排序集成
- 查询改写 (Query Rewriting)
- Redis 缓存层
- 用户反馈 👍/👎
- 前端虚拟滚动
- 数据库连接池优化

### Phase 6：测试 & 部署准备
- API 接口测试
- 前端页面联调
- 环境变量文档
- README 部署说明

## 开发约定

1. **后端**：所有 API 以 `/api/v1/` 为前缀，使用 RESTful 风格
2. **鉴权**：JWT Token 放在 `Authorization: Bearer <token>` 请求头
3. **流式响应**：使用 `text/event-stream` (SSE) 协议
4. **错误处理**：统一错误响应格式 `{ detail: string }`
5. **分页**：列表接口支持 `page` 和 `page_size` 参数
6. **代码注释**：关键逻辑必须用中文注释
7. **Git 提交**：使用语义化 commit message（feat/fix/docs/refactor）
