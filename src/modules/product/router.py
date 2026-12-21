from decimal import Decimal

from fastapi import APIRouter, Depends
from fastapi.params import Query

from src.Common.func_models import get_service
from src.Common.schemas import PageResult
from src.modules.product.schemas import ProductResponse
from src.modules.product.service import ProductService


router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("", response_model=PageResult[ProductResponse])
async def list_products(
    category: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(5, ge=1, le=100),
    service: ProductService = Depends(get_service(ProductService))
) -> PageResult[ProductResponse]:
    # 调用服务层
    products, total = await service.list_products(category=category, page=page, page_size=page_size)

    return PageResult(
        total=total,
        items=products,
        page=page,
        page_size=page_size
    )


@router.get("/candidates", response_model=list[ProductResponse])
async def list_products_limit(
    categories: list[str] = Query(min_length=1), # 最少一个分类
    premium_min: Decimal | None = None,
    limit_per_category: int = Query(5, ge=1, le=10), # 限制1-10
    service: ProductService = Depends(get_service(ProductService)),
)->list[ProductResponse]:
    return await service.list_products_limit(
        categories = categories,
        premium_min = premium_min,
        limit_per_category = limit_per_category
    )
