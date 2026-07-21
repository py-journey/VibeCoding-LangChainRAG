"""
FastAPI 应用入口
负责：创建应用实例、注册路由、配置 CORS、启动事件
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .db.database import init_db
from .db.models import User, UserRole
from .core.security import hash_password
from .api import auth, knowledge, chat, session


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动时：初始化数据库表 + 创建管理员账号
    关闭时：暂无需处理
    """
    # 启动：初始化数据库
    await init_db()
    print(f"[OK] 数据库初始化完成")

    # 启动：创建默认管理员账号
    from .db.database import async_session
    from sqlalchemy import select

    async with async_session() as db:
        result = await db.execute(
            select(User).where(User.username == settings.ADMIN_USERNAME)
        )
        admin = result.scalar_one_or_none()
        if admin is None:
            admin = User(
                username=settings.ADMIN_USERNAME,
                hashed_password=hash_password(settings.ADMIN_PASSWORD),
                role=UserRole.ADMIN,
            )
            db.add(admin)
            await db.commit()
            print(f"[OK] 管理员账号已创建: {settings.ADMIN_USERNAME}")
        else:
            print(f"[INFO] 管理员账号已存在: {settings.ADMIN_USERNAME}")

    yield  # 应用运行中...

    # 关闭：清理资源
    print("[INFO] 应用关闭中...")


# 创建应用
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="基于 LangChain 的电商 RAG 知识库问答系统",
    lifespan=lifespan,
)

# CORS 配置（开发阶段允许所有来源）
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(knowledge.router)
app.include_router(chat.router)
app.include_router(session.router)


# 健康检查
@app.get("/api/v1/health", tags=["系统"])
async def health_check():
    """服务健康检查接口"""
    return {"status": "ok", "version": settings.VERSION}
