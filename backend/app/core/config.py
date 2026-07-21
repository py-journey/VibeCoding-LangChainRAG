"""
全局配置模块
从 .env 文件和环境变量中读取所有配置项
"""
import os
from dotenv import load_dotenv

# 获取项目根目录（backend/）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 加载 .env 文件
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Settings:
    """应用配置类"""

    # ──── 项目基础 ────
    PROJECT_NAME: str = "电商RAG知识库问答系统"
    VERSION: str = "1.0.0"
    BASE_DIR: str = BASE_DIR

    # ──── LLM 配置（DeepSeek API，兼容 OpenAI 格式）────
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "deepseek-chat")

    # ──── Embedding 模型 ────
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh-v1.5")

    # HuggingFace 镜像站（国内加速）— 在 Settings 构造前设置环境变量
    _hf_endpoint: str = os.getenv("HF_ENDPOINT", "")
    if _hf_endpoint:
        os.environ["HF_ENDPOINT"] = _hf_endpoint

    # ──── 数据库 ────
    # 相对路径转绝对路径（避免工作目录问题）
    _db_url = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./data/app.db")
    DATABASE_URL: str = _db_url.replace("./", f"{BASE_DIR}/") if _db_url.startswith("sqlite") else _db_url

    # ──── ChromaDB ────
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", f"{BASE_DIR}/data/chromadb")

    # ──── 文件上传 ────
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", f"{BASE_DIR}/data/uploads")

    # ──── JWT 配置 ────
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))  # 默认 24 小时

    # ──── 管理员 ────
    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "123456")

    # ──── RAG 参数 ────
    RETRIEVAL_TOP_K: int = int(os.getenv("RETRIEVAL_TOP_K", "5"))
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))

    # ──── 服务配置 ────
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))


# 全局设置单例
settings = Settings()
