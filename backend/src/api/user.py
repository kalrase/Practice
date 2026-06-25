"""用户管理API。"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.user import User
from src.models.answer import UserAnswer
from src.api.auth import get_current_user, get_password_hash

router = APIRouter(prefix="/api/users", tags=["用户管理"])


# Pydantic模型
class UserUpdate(BaseModel):
    phone: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None
    role: Optional[str] = None
    password: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    username: str
    phone: Optional[str]
    email: Optional[str]
    is_active: bool
    role: str
    is_admin: bool
    created_at: str

    class Config:
        from_attributes = True


# API端点
@router.get("", response_model=dict)
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户列表。"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")

    query = db.query(User)

    if keyword:
        query = query.filter(
            User.username.contains(keyword) |
            User.phone.contains(keyword) |
            User.email.contains(keyword)
        )

    total = query.count()
    users = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "items": [
            UserResponse(
                id=u.id,
                username=u.username,
                phone=u.phone,
                email=u.email,
                is_active=u.is_active,
                role=u.role,
                is_admin=u.is_admin,
                created_at=u.created_at.strftime("%Y-%m-%d %H:%M:%S")
            )
            for u in users
        ],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户详情。"""
    if not current_user.is_admin and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="没有权限")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    return UserResponse(
        id=user.id,
        username=user.username,
        phone=user.phone,
        email=user.email,
        is_active=user.is_active,
        role=user.role,
        is_admin=user.is_admin,
        created_at=user.created_at.strftime("%Y-%m-%d %H:%M:%S")
    )


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新用户。"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    update_data = user_data.dict(exclude_unset=True)

    if "password" in update_data:
        update_data["password_hash"] = get_password_hash(update_data.pop("password"))

    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return UserResponse(
        id=user.id,
        username=user.username,
        phone=user.phone,
        email=user.email,
        is_active=user.is_active,
        role=user.role,
        is_admin=user.is_admin,
        created_at=user.created_at.strftime("%Y-%m-%d %H:%M:%S")
    )


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除用户。"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    db.delete(user)
    db.commit()
    return {"message": "删除成功"}
