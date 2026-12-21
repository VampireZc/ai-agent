import decimal
from typing import Optional

from sqlalchemy import BigInteger, String, text, Text, ARRAY, Numeric
from sqlalchemy.orm import Mapped, mapped_column
# 继承共用逻辑
from src.Common.models import Base, CreateAtMixin, UpdateAtMixin
class Products(Base, CreateAtMixin, UpdateAtMixin):
    __tablename__ = 'products'

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
        comment='产品主键'
    )
    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment='商城展示名称'
    )
    clause_name: Mapped[str] = mapped_column(
        String(300),
        nullable=False,
        comment='主条款文件名，包含 .pdf 后缀'
    )
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment='险种分类：医疗、重疾、意外或寿险'
    )
    insurer: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        comment='承保保险公司'
    )
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default='active',
        server_default=text("'active'::character varying"),
        comment='产品状态'
    )
    image_url: Mapped[Optional[str]] = mapped_column(Text, comment='产品展示图片地址')
    description: Mapped[Optional[str]] = mapped_column(Text, comment='产品简介')
    min_premium: Mapped[Optional[decimal.Decimal]] = mapped_column(
        Numeric(14, 2),
        comment='产品公开的最低年缴保费参考'
    )
    max_premium: Mapped[Optional[decimal.Decimal]] = mapped_column(
        Numeric(14, 2),
        comment='产品公开的最高保费参考，可为空'
    )
    target_group: Mapped[Optional[str]] = mapped_column(
        String(300),
        comment='适用人群说明'
    )
    highlights: Mapped[Optional[list[str]]] = mapped_column(
        ARRAY(Text()),
        comment='产品亮点列表'
    )