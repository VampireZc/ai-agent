import asyncio
import logging
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_milvus import Milvus, BM25BuiltInFunction

from src.infra.database import AsyncSessionFactory,close_session
from src.modules.product.repository import ProductRepository
from src.core.config import settings
from src.modules.product.models import Products
from src.rag.pipeline import RAGPipeline
from src.core.logger import get_logger

logger = get_logger(__name__)

def create_vector()-> Milvus:
    embeddings = DashScopeEmbeddings(
        model="qwen3.7-text-embedding-flash",
        dashscope_api_key=settings.dash_scope.api_key
    )

    return Milvus(
        embedding_function=embeddings,
        collection_name="insurance_collection",
        builtin_function=BM25BuiltInFunction(analyzer_params={"type": "chinese"}),
        vector_field=["dense", "sparse"],
        connection_args={"uri": settings.milvus.milvus_url},
        auto_id=True,
    )

async def find_all_products()-> list[Products]:
    async with AsyncSessionFactory() as session:
        repository = ProductRepository(session)
        products, _ = await repository.get_product_list(category="medical", id=4)
        return products


# 主函数
async def main()-> None:
    vector_store = create_vector()
    pipeline = RAGPipeline(vector_store=vector_store)

    try:
        products = await find_all_products()
        for pro in products:
            logger.info(f"开始处理保险产品: {pro.id}, {pro.name}")
           # 初始化RAGPipeline
            await pipeline.init(pro)

    finally:
        logger.info("关闭RAGPipeline")
        pipeline.close()
        vector_store.client.close()
        await close_session()


if __name__ == "__main__":
    asyncio.run(main())