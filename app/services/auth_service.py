"""AuthService - 用户认证服务

提供用户注册、登录、Token验证等认证相关功能。
"""

from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config import settings
from app.models import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """用户认证服务"""

    # ------------------------------------------------------------------
    # 密码加密
    # ------------------------------------------------------------------
    @staticmethod
    def hash_password(password: str) -> str:
        """对明文密码进行 bcrypt 哈希加密"""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """验证明文密码与哈希密码是否匹配"""
        return pwd_context.verify(plain_password, hashed_password)

    # ------------------------------------------------------------------
    # JWT Token
    # ------------------------------------------------------------------
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """生成 JWT access token

        Args:
            data: 需要编码到 token 中的数据，通常包含 {"sub": user_id}
            expires_delta: 过期时间增量，默认使用配置中的值

        Returns:
            编码后的 JWT token 字符串
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @staticmethod
    def decode_access_token(token: str) -> dict:
        """解码并验证 JWT token

        Args:
            token: JWT token 字符串

        Returns:
            解码后的 payload 字典

        Raises:
            ValueError: token 无效或已过期
        """
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload
        except JWTError as e:
            raise ValueError(f"无效的认证凭据: {e}")

    @staticmethod
    def verify_token(token: str) -> Optional[dict]:
        """验证 token 并返回 payload，无效时返回 None（不抛异常）"""
        try:
            return AuthService.decode_access_token(token)
        except ValueError:
            return None

    # ------------------------------------------------------------------
    # 用户注册
    # ------------------------------------------------------------------
    @staticmethod
    def register(db: Session, username: str, password: str, phone: Optional[str] = None, email: Optional[str] = None) -> User:
        """用户注册

        Args:
            db: 数据库会话
            username: 用户名（唯一）
            password: 明文密码（将被加密存储）
            phone: 手机号（可选，唯一）
            email: 邮箱（可选，唯一）

        Returns:
            创建成功的 User 对象

        Raises:
            ValueError: 用户名/手机号/邮箱已存在
        """
        # 检查用户名唯一性
        if db.query(User).filter(User.username == username).first():
            raise ValueError("用户名已存在")

        # 检查手机号唯一性
        if phone and db.query(User).filter(User.phone == phone).first():
            raise ValueError("手机号已被注册")

        # 检查邮箱唯一性
        if email and db.query(User).filter(User.email == email).first():
            raise ValueError("邮箱已被注册")

        user = User(
            username=username,
            password_hash=AuthService.hash_password(password),
            phone=phone,
            email=email,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    # ------------------------------------------------------------------
    # 用户登录
    # ------------------------------------------------------------------
    @staticmethod
    def login(db: Session, username: str, password: str) -> str:
        """用户登录并返回 JWT token

        Args:
            db: 数据库会话
            username: 用户名
            password: 明文密码

        Returns:
            JWT access token 字符串

        Raises:
            ValueError: 用户名或密码错误、用户已被禁用
        """
        user = db.query(User).filter(User.username == username).first()
        if not user or not AuthService.verify_password(password, user.password_hash):
            raise ValueError("用户名或密码错误")

        if not user.is_active:
            raise ValueError("用户已被禁用")

        token = AuthService.create_access_token(data={"sub": user.id})
        return token

    # ------------------------------------------------------------------
    # 获取用户信息
    # ------------------------------------------------------------------
    @staticmethod
    def get_user_by_token(db: Session, token: str) -> Optional[User]:
        """通过 token 获取用户信息

        Args:
            db: 数据库会话
            token: JWT token 字符串

        Returns:
            User 对象，token 无效或用户不存在时返回 None
        """
        payload = AuthService.verify_token(token)
        if not payload:
            return None

        user_id = payload.get("sub")
        if user_id is None:
            return None

        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            return None

        return user

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """通过用户 ID 获取用户信息"""
        return db.query(User).filter(User.id == user_id, User.is_active == True).first()
