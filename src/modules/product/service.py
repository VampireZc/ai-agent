from decimal import Decimal
from typing import Any

from sqlalchemy import Result
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.product.models import Products
from src.modules.product.repository import ProductRepository


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProductRepository(session)

    async def list_products(
        self,
        page: int = 1,
        page_size: int = 5,
        category: str | None = None
    )-> tuple[Any, Result[Any]]:
        # 调用repository层获取数据
        products, total = await self.repository.get_product_list(
            category=category,
            page=page,
            page_size=page_size
        )
        return products, total

    # 查询指定数量的产品
    async def list_products_limit(
        self,
        categories: list[str],
        premium_min: Decimal | None = None,
        limit_per_category: int | None = None,
    ) -> list[Products]:
        products_all : list[Products] = []

        # 遍历每个分类，获取指定数量的产品
        for category in dict.fromkeys(categories):
            products = await self.repository.get_product_by_limit(
                category,
                premium_min,
                limit_per_category
            )
            products_all.extend(products)

        return products_all
