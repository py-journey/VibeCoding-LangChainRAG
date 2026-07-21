"""
测试 core/security.py — JWT Token + bcrypt 密码
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


class TestPassword:
    """密码加密和校验"""

    def test_hash_password_returns_string(self):
        """哈希密码返回字符串"""
        hashed = hash_password("123456")
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    def test_hash_is_different_each_time(self):
        """相同密码每次生成不同哈希（盐值随机）"""
        h1 = hash_password("123456")
        h2 = hash_password("123456")
        assert h1 != h2

    def test_verify_correct_password(self):
        """校验正确密码返回 True"""
        hashed = hash_password("mypassword")
        assert verify_password("mypassword", hashed) is True

    def test_verify_wrong_password(self):
        """校验错误密码返回 False"""
        hashed = hash_password("correct")
        assert verify_password("wrong", hashed) is False

    def test_verify_empty_password(self):
        """空密码校验"""
        hashed = hash_password("abc")
        assert verify_password("", hashed) is False

    def test_hash_empty_password(self):
        """空密码也能加密"""
        hashed = hash_password("")
        assert isinstance(hashed, str)
        assert verify_password("", hashed) is True


class TestJWT:
    """JWT Token 生成和验证"""

    def test_create_access_token(self):
        """正常生成 Token"""
        token = create_access_token({"user_id": 1, "username": "admin"})
        assert isinstance(token, str)
        assert len(token) > 0

    def test_decode_valid_token(self):
        """解析有效 Token"""
        token = create_access_token({"user_id": 1, "role": "admin"})
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["user_id"] == 1
        assert payload["role"] == "admin"

    def test_decode_invalid_token(self):
        """解析无效 Token 返回 None"""
        assert decode_access_token("invalid_token") is None

    def test_decode_empty_token(self):
        """空 Token 返回 None"""
        assert decode_access_token("") is None

    def test_token_contains_exp(self):
        """Token 包含过期时间"""
        token = create_access_token({"user_id": 1})
        payload = decode_access_token(token)
        assert "exp" in payload

    def test_different_users_different_tokens(self):
        """不同用户生成不同 Token"""
        t1 = create_access_token({"user_id": 1})
        t2 = create_access_token({"user_id": 2})
        assert t1 != t2
