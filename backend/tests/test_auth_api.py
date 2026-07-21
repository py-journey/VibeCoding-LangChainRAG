"""
测试 api/auth.py — 注册、登录、修改密码接口
使用 FastAPI TestClient
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.db.database import init_db, async_session


@pytest.fixture(autouse=True)
async def setup_db():
    """每个测试前初始化数据库"""
    await init_db()


@pytest.fixture
async def client():
    """Async HTTP 测试客户端"""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


class TestRegister:
    """用户注册"""

    async def test_register_success(self, client):
        """正常注册返回 Token"""
        res = await client.post("/api/v1/auth/register", json={
            "username": "newuser", "password": "123456"
        })
        assert res.status_code == 200
        data = res.json()
        assert "access_token" in data
        assert data["username"] == "newuser"
        assert data["role"] == "user"

    async def test_register_duplicate(self, client):
        """重复用户名返回 400"""
        await client.post("/api/v1/auth/register", json={
            "username": "dup", "password": "123456"
        })
        res = await client.post("/api/v1/auth/register", json={
            "username": "dup", "password": "123456"
        })
        assert res.status_code == 400
        assert "已存在" in res.json()["detail"]

    async def test_register_short_password(self, client):
        """密码太短返回 422"""
        res = await client.post("/api/v1/auth/register", json={
            "username": "user1", "password": "123"
        })
        assert res.status_code == 422

    async def test_register_short_username(self, client):
        """用户名太短返回 422"""
        res = await client.post("/api/v1/auth/register", json={
            "username": "a", "password": "123456"
        })
        assert res.status_code == 422


class TestLogin:
    """用户登录"""

    async def test_admin_login(self, client):
        """管理员登录成功"""
        res = await client.post("/api/v1/auth/login", json={
            "username": "admin", "password": "123456"
        })
        assert res.status_code == 200
        data = res.json()
        assert data["role"] == "admin"
        assert data["username"] == "admin"

    async def test_login_wrong_password(self, client):
        """错误密码返回 401"""
        res = await client.post("/api/v1/auth/login", json={
            "username": "admin", "password": "wrong"
        })
        assert res.status_code == 401

    async def test_login_not_exist(self, client):
        """不存在的用户返回 401"""
        res = await client.post("/api/v1/auth/login", json={
            "username": "nobody", "password": "123456"
        })
        assert res.status_code == 401


class TestGetMe:
    """获取当前用户信息"""

    async def test_get_me_with_token(self, client):
        """带 Token 获取用户信息"""
        # 先登录
        login_res = await client.post("/api/v1/auth/login", json={
            "username": "admin", "password": "123456"
        })
        token = login_res.json()["access_token"]

        res = await client.get("/api/v1/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert res.status_code == 200
        assert res.json()["username"] == "admin"

    async def test_get_me_without_token(self, client):
        """无 Token 返回 401"""
        res = await client.get("/api/v1/auth/me")
        assert res.status_code == 401


class TestChangePassword:
    """修改密码"""

    async def test_change_password_success(self, client):
        """修改密码成功"""
        # 注册新用户
        reg_res = await client.post("/api/v1/auth/register", json={
            "username": "pwduser", "password": "oldpass"
        })
        token = reg_res.json()["access_token"]

        # 修改密码
        res = await client.put("/api/v1/auth/change-password", json={
            "old_password": "oldpass", "new_password": "newpass"
        }, headers={"Authorization": f"Bearer {token}"})
        assert res.status_code == 200

        # 用旧密码登录失败
        res = await client.post("/api/v1/auth/login", json={
            "username": "pwduser", "password": "oldpass"
        })
        assert res.status_code == 401

        # 用新密码登录成功
        res = await client.post("/api/v1/auth/login", json={
            "username": "pwduser", "password": "newpass"
        })
        assert res.status_code == 200

    async def test_change_password_wrong_old(self, client):
        """旧密码错误返回 400"""
        token = (await client.post("/api/v1/auth/login", json={
            "username": "admin", "password": "123456"
        })).json()["access_token"]

        res = await client.put("/api/v1/auth/change-password", json={
            "old_password": "wrongold", "new_password": "newpass"
        }, headers={"Authorization": f"Bearer {token}"})
        assert res.status_code == 400
