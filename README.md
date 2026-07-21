# 🛒 电商 RAG 知识库问答系统

基于 **LangChain** 框架开发的企业级 RAG（检索增强生成）知识库问答系统。针对电商平台商品信息进行智能问答，支持知识库管理、流式对话、多用户多会话。

## ✨ 功能特性

- 📚 **知识库管理** — 上传文档自动解析、切片、向量化（PDF/Word/MD/TXT/CSV）
- 🤖 **RAG 智能问答** — 检索增强生成，回答自动标注引用来源
- ⚡ **流式输出** — LLM 逐字生成，实时显示（SSE）
- 👥 **多用户系统** — 注册/登录/JWT 鉴权/角色管理
- 💬 **多会话管理** — 每用户独立会话，历史持久化，随时找回
- 🔒 **权限控制** — 管理员知识库管理，普通用户仅问答
- 🧪 **单元测试** — 35 个测试用例全部通过

## 🏗️ 技术栈

| 层级 | 技术 |
|------|------|
| **前端** | React 19 + Ant Design 6 + TypeScript |
| **后端** | Python 3.13 + FastAPI |
| **LLM** | DeepSeek API (deepseek-chat) |
| **Embedding** | BAAI/bge-small-zh-v1.5（本地） |
| **向量数据库** | ChromaDB |
| **数据库** | SQLite（开发）/ PostgreSQL（生产） |
| **框架** | LangChain + langchain-community + langchain-chroma |

## 📁 项目结构

```
langchainrawdianshangwenda/
├── backend/
│   ├── app/
│   │   ├── api/           # API 路由（auth/chat/knowledge/session）
│   │   ├── core/           # 核心（config/security/deps）
│   │   ├── db/            # 数据库（models/database）
│   │   └── rag/            # RAG 引擎（loader/splitter/embeddings/vectorstore/chain/prompts）
│   ├── tests/              # pytest 测试
│   ├── data/               # ChromaDB + 上传文件
│   └── run.py              # 启动入口
├── frontend/
│   ├── src/
│   │   ├── pages/          # 页面（Login/Chat/AdminKB/Profile）
│   │   ├── components/     # 组件（Layout/MessageBubble/CitationCard/SessionList）
│   │   ├── services/       # API 封装
│   │   ├── store/          # 状态管理（Zustand）
│   │   └── __tests__/      # vitest 测试
│   └── vite.config.ts
├── .claude/
│   └── commands/           # Claude Code 命令（unit-test）
└── CLAUDE.md               # 项目技术方案
```

## 🚀 快速开始

### 环境要求

- Node.js >= 18
- Python >= 3.11
- Git Bash（Windows）

### 1. 克隆项目

```bash
git clone git@gitee.com:rong-6/langchainrawdianshangwenda.git
cd langchainrawdianshangwenda
```

### 2. 后端配置

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 复制配置文件
cp .env.example .env

# 编辑 .env，填入 DeepSeek API Key
# DEEPSEEK_API_KEY=sk-your-key-here

# 启动后端
python run.py
# → http://localhost:8000
# → API 文档: http://localhost:8000/docs
```

### 3. 前端配置

```bash
cd frontend

# 安装依赖
npm install

# 启动前端
npm run dev
# → http://localhost:3000
```

### 4. 登录使用

| 角色 | 账号 | 密码 |
|------|------|------|
| 管理员 | 注册后首个账号自动为 admin | — |
| 普通用户 | 自行注册 | — |

> 首次启动会自动创建数据库和管理员账号（admin / 123456，可在 `.env` 中修改）。

## 🧪 运行测试

```bash
# 后端测试（35 个用例）
cd backend && python -m pytest tests/ -v

# 前端测试
cd frontend && npm test
```

## 📋 RAG 问答流程

```
用户问题 → Embedding 向量化 → ChromaDB 检索 Top-K
    → BGE Rerank 重排序 → Prompt 拼装（系统提示词 + 引用片段 + 历史）
    → DeepSeek LLM 流式生成 → 返回回答 + 引用来源
```

## 🔑 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 | — |
| `LLM_MODEL` | 使用的模型 | `deepseek-chat` |
| `EMBEDDING_MODEL` | Embedding 模型 | `BAAI/bge-small-zh-v1.5` |
| `DATABASE_URL` | 数据库地址 | `sqlite+aiosqlite:///./data/app.db` |
| `SECRET_KEY` | JWT 密钥 | — |
| `ADMIN_USERNAME` | 管理员用户名 | `admin` |
| `ADMIN_PASSWORD` | 管理员密码 | `123456` |

## 📝 开发阶段

- [x] **Phase 1** — 项目初始化 + 用户认证
- [x] **Phase 2** — 知识库管理（文档上传/解析/向量化）
- [x] **Phase 3** — RAG 问答引擎（流式 SSE + 引用溯源）
- [x] **Phase 4** — 多用户多会话管理
- [ ] **Phase 5** — 性能优化（Rerank/Redis/查询改写）
- [ ] **Phase 6** — 测试 & 部署准备

## 📄 License

MIT
