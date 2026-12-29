from decimal import Decimal
from typing import Any, Sequence

from sqlalchemy import select, func, Result
from sqlalchemy.ext.asyncio import AsyncSession
from src.modules.product.models import Products
from src.core.logger import get_logger
logger = get_logger(__name__)

class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # 查询产品列表
    async def get_product_list(
        self,
        page: int = 1,
        page_size: int = 5,
        category: str | None = None,
        id: int | None = None,
    )-> tuple[Sequence[Products], int]:
        conditions = [Products.status == 'active'] #默认条件
        if category:
            conditions.append(Products.category == category)
        if id:
            conditions.append(Products.id == id)

        rows = await self.session.execute(  # 开始查询列表
            select(Products)
            .where(*conditions)
            .order_by(Products.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        total = await self.session.execute(
            select(func.count()).select_from(Products).where(*conditions)
        )
        logger.info("查询产品列表成功")
        return rows.scalars().all() , total.scalar_one()

    # 查询所有的
    async def get_all_products(self)-> list[Products]:
        rows = await self.session.execute(select(Products))
        logger.info("查询所有产品成功")
        return rows.scalars().all()

    # 查询指定数量的产品
    async def get_product_by_limit(
        self,
        category: str,
        premium_min: Decimal | None = None,
        limit: int | None = None,
    )-> list[Products]:
        conditions = [Products.status == "active", Products.category == category]
        if premium_min:
            conditions.append(Products.min_premium <= premium_min)

        category_ = await self.session.execute(
            select(Products)
            .where(*conditions)
            .order_by(
                Products.min_premium.asc().nullslast(), # 按最小保费升序排列，null值排最后
                Products.id.desc()
            )
            .limit(limit)
        )
        return category_.scalars().all()

