"""
认证相关接口：注册、登录、修改密码、获取当前用户信息
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.security import hash_password, verify_password, create_access_token
from ..core.deps import get_current_user
from ..db.database import get_db
from ..db.models import User, UserRole

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])


# ──── 请求/响应模型 ────

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=100, description="密码")


class LoginRequest(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., description="旧密码")
    new_password: str = Field(..., min_length=6, max_length=100, description="新密码")


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str
    role: str


class UserInfoResponse(BaseModel):
    user_id: int
    username: str
    role: str

    class Config:
        from_attributes = True


# ──── 注册 ────

@router.post("/register", response_model=TokenResponse, summary="用户注册")
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """
    注册新用户，默认角色为 user。
    注册成功后直接返回 Token（自动登录）。
    """
    # 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == req.username))
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在",
        )

    # 创建用户
    user = User(
        username=req.username,
        hashed_password=hash_password(req.password),
        role=UserRole.USER,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # 生成 Token
    token = create_access_token(data={
        "user_id": user.id,
        "username": user.username,
        "role": user.role.value,
    })

    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role.value,
    )


# ──── 登录 ────

@router.post("/login", response_model=TokenResponse, summary="用户登录")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    用户名 + 密码登录，返回 JWT Token。
    """
    result = await db.execute(select(User).where(User.username == req.username))
    user = result.scalar_one_or_none()

    if user is None or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )

    token = create_access_token(data={
        "user_id": user.id,
        "username": user.username,
        "role": user.role.value,
    })

    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role.value,
    )


# ──── 获取当前用户信息 ────

@router.get("/me", response_model=UserInfoResponse, summary="获取当前用户信息")
async def get_me(current_user: User = Depends(get_current_user)):
    """
    返回当前登录用户的基本信息（需携带 Token）。
    """
    return UserInfoResponse(
        user_id=current_user.id,
        username=current_user.username,
        role=current_user.role.value,
    )


# ──── 修改密码 ────

@router.put("/change-password", summary="修改密码")
async def change_password(
    req: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    已登录用户修改自己的密码，需验证旧密码。
    """
    if not verify_password(req.old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码错误",
        )

    current_user.hashed_password = hash_password(req.new_password)
    await db.commit()

    return {"message": "密码修改成功"}
