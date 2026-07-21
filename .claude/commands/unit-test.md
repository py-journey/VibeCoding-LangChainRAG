---
name: unit-test
description: 审查项目代码并运行单元测试，生成测试报告
---

# 🧪 单元测试

按以下步骤完成代码审查和测试：

## 1. 检查测试依赖

### 前端 (React + Vite)

检查 `frontend/package.json` 中是否已安装以下依赖，如有缺失则自动安装：

- `vitest` — 测试框架
- `@testing-library/react` — React 组件测试工具
- `@testing-library/jest-dom` — DOM 断言扩展
- `jsdom` — 模拟浏览器环境

```bash
cd frontend && npm install -D vitest @testing-library/react @testing-library/jest-dom jsdom
```

### 后端 (Python FastAPI)

检查 `backend/requirements.txt` 中是否已包含以下依赖，如有缺失则自动安装：

- `pytest` — Python 测试框架
- `httpx` — FastAPI HTTP 测试客户端（异步）

```bash
cd backend && pip install pytest httpx
```

## 2. 检查测试配置

### 前端 vitest 配置

检查 `frontend/vite.config.ts` 是否包含 test 配置，如果没有则添加：

```ts
/// <reference types="vitest/config" />
export default defineConfig({
  // ... 原有配置
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test-setup.ts',
  },
})
```

并在 `frontend/src/test-setup.ts` 中引入 jest-dom：

```ts
import '@testing-library/jest-dom/vitest';
```

### 后端 pytest 配置

检查 `backend/pytest.ini` 或 `backend/pyproject.toml`，如果不存在则创建 `backend/pytest.ini`：

```ini
[pytest]
testpaths = tests
python_files = test_*.py
asyncio_mode = auto
```

## 3. 扫描项目源码

扫描以下目录，识别所有待测试模块：

### 后端
- `backend/app/api/` — API 路由（auth、knowledge、chat、session）
- `backend/app/core/` — 核心模块（config、security）
- `backend/app/db/` — 数据库层（models、crud）
- `backend/app/rag/` — RAG 引擎（loader、splitter、embeddings、vectorstore、chain、prompts）

### 前端
- `frontend/src/services/` — API 服务封装
- `frontend/src/store/` — 状态管理（authStore）
- `frontend/src/components/` — 组件（Layout、MessageBubble、CitationCard、SessionList、DocumentUpload）
- `frontend/src/pages/` — 页面（Login、Register、Chat、AdminKB、Profile）

列出将要测试的模块清单，告知用户。

## 4. 编写测试用例

按以下优先级为模块编写测试：

### 后端（优先）
1. **core/security.py** — hash_password、verify_password、create_access_token、decode_access_token
2. **core/config.py** — 配置加载和默认值
3. **api/auth.py** — 注册、登录、修改密码接口
4. **api/knowledge.py** — 知识库上传、列表、删除（含权限校验）
5. **api/session.py** — 会话 CRUD
6. **api/chat.py** — 问答接口

测试文件放在 `backend/tests/` 目录下，命名规则：`test_模块名.py`

### 前端（其次）
1. **services/api.ts** — Axios 实例和拦截器
2. **store/authStore.ts** — 认证状态管理
3. **components/** — 组件渲染测试
4. **pages/** — 页面功能测试

测试文件放在 `frontend/src/__tests__/` 目录下，命名规则：`模块名.test.ts` / `模块名.test.tsx`

### 测试要点
- 工具函数：正常输入、边界值、异常输入
- API 接口：正常请求、参数校验、权限拦截、错误处理
- React 组件：是否正常渲染、props 传递、事件触发
- 页面组件：关键 DOM 元素是否存在、用户交互是否正常

## 5. 运行测试

确保 `frontend/package.json` 的 `scripts` 中有 `test` 命令：

```json
"test": "vitest run"
```

确保 `backend/` 可以运行 pytest：

```bash
cd backend && python -m pytest tests/ -v
```

## 6. 生成测试报告

根据测试结果，输出一份结构化报告：

```
========== 🧪 测试报告 ==========

📊 总览
  后端测试文件：X 个
  前端测试文件：X 个
  测试用例：X 个
  通过：✅ X 个
  失败：❌ X 个
  通过率：XX%

📁 后端模块详情
  core/security.py
    ✅ test_hash_password — 正常加密
    ✅ test_verify_password — 密码校验通过
    ❌ test_create_access_token — Token 过期校验失败
    ...

📁 前端模块详情
  services/api.ts
    ✅ 请求拦截器 — 自动附带 Token
    ✅ 响应拦截器 — 401 自动跳转
    ...

📝 未覆盖模块
  - backend/app/rag/chain.py（需要 mock LLM，建议补充测试）
  - frontend/src/pages/Chat.tsx（依赖 SSE 流，建议 E2E 测试）

🔧 建议修复
  1. ...
  2. ...

===============================
```

## 注意事项

- **优先测试纯函数和工具模块**（性价比最高），如 security.py、authStore.ts
- **API 测试使用 FastAPI TestClient**，可以 mock 数据库和外部依赖
- **RAG 引擎模块**（chain.py、retriever.py）依赖外部 LLM 和 Embedding，建议 mock 后测试逻辑流程
- **组件测试**优先测试 UI 渲染和交互逻辑，跳过浏览器特定 API（需要 E2E 覆盖）
- 测试报告要简洁明了，突出问题和建议
