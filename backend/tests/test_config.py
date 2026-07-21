"""
测试 core/config.py — 配置加载和默认值
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import Settings


class TestSettings:
    """配置模块测试"""

    def test_default_values(self):
        """所有配置项都有默认值"""
        settings = Settings()
        assert settings.PROJECT_NAME != ""
        assert settings.VERSION != ""
        assert settings.LLM_MODEL == "deepseek-chat"
        assert settings.JWT_ALGORITHM == "HS256"
        assert settings.JWT_EXPIRE_MINUTES > 0
        assert settings.RETRIEVAL_TOP_K > 0
        assert settings.CHUNK_SIZE > 0
        assert settings.CHUNK_OVERLAP >= 0

    def test_admin_defaults(self):
        """管理员默认账号配置"""
        settings = Settings()
        assert settings.ADMIN_USERNAME == "admin"
        assert settings.ADMIN_PASSWORD == "123456"

    def test_rag_params(self):
        """RAG 参数合理"""
        settings = Settings()
        assert settings.RETRIEVAL_TOP_K >= 1
        assert settings.CHUNK_SIZE >= 100
        assert settings.CHUNK_OVERLAP < settings.CHUNK_SIZE

    def test_host_port(self):
        """服务和端口配置"""
        settings = Settings()
        assert settings.HOST in ("0.0.0.0", "127.0.0.1", "localhost")
        assert 1 <= settings.PORT <= 65535
