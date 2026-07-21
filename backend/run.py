"""
启动脚本
用法：python run.py
等价于：uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""
import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    print(f"[启动] {settings.PROJECT_NAME} v{settings.VERSION}")
    print(f"[服务] http://{settings.HOST}:{settings.PORT}")
    print(f"[文档] http://{settings.HOST}:{settings.PORT}/docs")
    print(f"[模式] 热重载已启用")

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level="info",
    )
