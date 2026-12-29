
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column

from src.common.models import Base
from sqlalchemy import BigInteger, String, text
class Users(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment='用户主键')
    username: Mapped[str] = mapped_column(String(80), nullable=False, comment='登录用户名')
    email: Mapped[str] = mapped_column(String(160), nullable=False, comment='用户邮箱')
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False, comment='加密后的登录密码')
    status: Mapped[str] = mapped_column(String(30), nullable=False, server_default=text("'active'::character varying"), comment='账户状态')
    display_name: Mapped[Optional[str]] = mapped_column(String(100), comment='用户展示名称')

