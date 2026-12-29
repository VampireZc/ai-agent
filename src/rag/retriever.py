from langchain_milvus import Milvus
from pymilvus import Function, FunctionType
from src.rag.models import ParentChunk
from src.infra.database import AsyncSessionFactory
from src.rag.repository import ParentChunkRepository
from src.core.logger import get_logger
logger = get_logger(__name__)


def create_cross_encoder_ranker(queries: list[str]):
    logger.info("执行了重排模型")
    return Function(
        name="dashscope_semantic_ranker",  # ranker名词，唯一即可
        input_field_names=["text"],  # 原始文档字段
        function_type=FunctionType.RERANK,  # ranker类型，这里是固定值
        params={
            "reranker": "model",  # rerank类型，基于模型rerank，也就是cross-encoder
            "provider": "ali",  # rerank模型提供者
            "model_name": "gte-rerank-v2",  # rerank模型名称
            "queries": queries,  # 查询条件
            "max_client_batch_size": 5,  # 向模型发送请求时的批处理限制
        },
    )


class ParentChunkRetriever:
    def __init__(self, vector_store: Milvus):
        self.vector_store = vector_store

    async def retriever(self, query: str, product_id: int, k: int = 3) -> list[ParentChunk]:
        child_chunks = await self.vector_store.asimilarity_search(
            query,
            k,
            fetch_k=10, # 返回的向量数量
            expr=f"product_id == '{product_id}'",
            reranker=create_cross_encoder_ranker([query]),
        )

        logger.info("召回的子切片", child_chunks=child_chunks)
        # 从子切片中获取父切片ID
        parent_ids = dict.fromkeys(
            child.metadata.get("parent_id")
            for child in child_chunks
        )

        if not parent_ids:
            return []

        # 查询父切片
        async with AsyncSessionFactory() as session:
            repo = ParentChunkRepository(session)
            parent_chunks = await repo.insurance_get_by_ids(list(parent_ids))

        if not len(parent_chunks) == 0:
            return []

        logger.info("召回的父切片", parent_chunks=parent_chunks)

        parent_map = {
            str(parent.id): parent
            for parent in parent_chunks
        }

        parent_list = [
            parent_map.get(id)
            for id in parent_ids
        ]

        return parent_list





