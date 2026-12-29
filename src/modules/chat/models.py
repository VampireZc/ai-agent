from uuid import UUID,uuid4

from sqlalchemy import Uuid, BigInteger, String, DateTime, text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from src.common.models import Base, CreateAtMixin, UpdateAtMixin


class ChatThreads(Base, CreateAtMixin, UpdateAtMixin):
    __tablename__ = 'chat_threads'

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment='JWT 中解析出的业务用户主键')
    title: Mapped[str] = mapped_column(String(200), nullable=False, server_default=text("'新会话'::character varying"), comment='会话列表展示标题')
