from langchain_milvus import Milvus, BM25BuiltInFunction
from langchain_community.embeddings import DashScopeEmbeddings

from src.rag.retriever import ParentChunkRetriever
from src.rag.pipeline import RAGPipeline
from src.core.config import settings

from src.core.logger import get_logger
logger = get_logger(__name__)

logger.info("初始化RAG组件")

# 初始化向量库
embeddings = DashScopeEmbeddings(
    model="qwen3.7-text-embedding-flash",
    dashscope_api_key=settings.dash_scope.api_key
)

# 初始化VectorStore
vector_store = Milvus(
    embedding_function=embeddings,
    collection_name="insurance_collection",
    builtin_function=BM25BuiltInFunction(analyzer_params={"type": "chinese"}),
    vector_field=["dense", "sparse"],
    connection_args={"uri": settings.milvus.milvus_url},
    auto_id=True,
)

pipeline = RAGPipeline(vector_store)
retriever = ParentChunkRetriever(vector_store)

def close_rag() -> None:
    """关闭RAG组件"""
    pipeline.close()
    vector_store.client.close()
    logger.info("RAG组件已关闭")

# 导出
__all__ = ['pipeline', 'retriever', 'close_rag']