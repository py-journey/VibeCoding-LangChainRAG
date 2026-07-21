"""
数据库连接管理
使用 SQLAlchemy 异步引擎，开发阶段用 SQLite
"""
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from ..core.config import settings

# 创建异步引擎
# SQLite: connect_args 只对同步有效，异步直接用 URL
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,  # 生产环境关闭 SQL 日志
)

# 异步会话工厂
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    """所有 ORM 模型的基类"""
    pass


async def get_db() -> AsyncSession:
    """FastAPI 依赖注入：每次请求获取一个数据库会话，用完自动关闭"""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """
    初始化数据库：创建所有表
    在应用启动时调用
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
