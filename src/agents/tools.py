from decimal import Decimal

from fastapi.encoders import jsonable_encoder
from langchain_core.tools import tool
from langgraph.config import get_stream_writer
from src.rag.models import ParentChunk
from src.infra.database import AsyncSessionFactory
from src.modules.product.models import Products
from src.modules.product.service import ProductService
from src.core.logger import get_logger
logger = get_logger(__name__)


@tool
async def query_conditions_products(
    categories: list[str],
    premium_min: Decimal | None = None,
    limit_per_category: int = 5
):
    """
        根据险种和保费条件查询可用于推荐的候选保险产品。当用户咨询具体保险产品或需要保险产品推荐时使用。

        Args:
            categories: 产品分类列表，可选值为 medical、critical_illness、life、accident。
            premium_min: 最低保费上限，可选参数，只返回最低保费小于该值的产品。
            limit_per_category: 每个险种最多返回的产品数量，可选参数，默认5。
    """
    async with AsyncSessionFactory() as session:
        service = ProductService(session)
        products: list[Products] = await service.list_products_limit(
            categories=categories,
            premium_min=premium_min,
            limit_per_category=limit_per_category
        )
        logger.info("查询工具指定产品", products=products)
        return jsonable_encoder(products)


@tool
async def query_product_clause(
    query: str,
    product_id: int,
    k: int = 3,
):
    """查询指定保险产品的条款内容。

        Args:
            query: 需要从保险条款中查询的问题。
            product_id: 保险产品ID。
        """
    logger.info("调用工具保险条款查询", query=query, product_id=product_id, k=k)
    from src.rag import retriever
    chunk: list[ParentChunk] = await retriever.retriever(
        query=query,
        k=k,
        product_id=product_id
    )
    logger.info("返回结果chunk", chunk=chunk)
    if not chunk:
        return "未找到相关保险条款"

    # 返回结果
    sources = {
        f"""ref-{i:03d}""": {
            "product_id": chunk.product_id,
            "clause_name": chunk.clause_name,
            "section_path": chunk.section_path,
            "content": chunk.content,
        }
        for i, chunk in enumerate(chunk,start=1)
    }

    writer = get_stream_writer()
    writer({"type": "additional_info", "data": sources})

    logger.info("返回结果result", result=sources)
    return jsonable_encoder(sources)
