import logging
from uuid import uuid4

from langchain.chat_models import init_chat_model
from langchain_core.documents import Document
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_milvus import Milvus
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)
from mineru import MinerU

from src.infra.database import AsyncSessionFactory
from src.rag.models import ParentChunk
from src.core.config import settings
from src.modules.product.models import Products
from src.rag.repository import ParentChunkRepository
from pathlib import Path
from src.core.logger import get_logger


logger = get_logger(__name__)


MARKDOWN_OPTIMIZATION_PROMPT = """
下面这份Markdown文档是从保险条款PDF解析得来，由于PDF中的各个小节是以表格形式存在，所以解析时出现错乱。你分析内容，帮我转为格式正确的Markdown，特别是标题编号要正确。
- 标题等级要从1级标题开始，逐层增加，目录和文档名不计入标题等级。
- 输出结果中不要包含正文开始之前的部分。
- 输出结果只包含Markdown正文，不要解释或代码围栏。
- 不要修改保险条款。
""".strip()

class RAGPipeline:
    def __init__(self, vector_store: Milvus):
        # 初始变量
        self._vector_store = vector_store

        # miner
        self.miner_client = MinerU(settings.rag_info.miner_token)

        # model
        self.model = init_chat_model(
            model="qwen4-max",
            model_provider="openai",
            extra_body={"enable_thinking": False},
            api_key=settings.dash_scope.api_key,
            base_url=settings.dash_scope.api_base_url,
            max_tokens=10000
        )
        # 父切片器
        self.markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=[
                ("##", "h1"),
                ("###", "h2"),
                ("####", "h3")
            ],
            strip_headers=True
        )
        # 子切片器
        self.child_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "；", ";", "，", ","],
            keep_separator="end",
        )


    async def init(self, product: Products) -> None:
        logger.info("开始初始化RAG管道")
        # 获取优化后的md
        markdown =  self._optimize_markdown(product.clause_name)

        # 切分父子模块
        parent_chunks, child_chunks =  self._chunk(markdown, product)

        # 子切片存入向量库
        self._save_child_chunks(product.id, child_chunks)

        # 父切片存入数据库
        await self._save_parent_chunks(product.id, parent_chunks)

    def _optimize_markdown(self, clause_name: str) -> str:
        logger.info("开始优化Markdown")
        file_path = f"{settings.resources_dir}/{clause_name}"
        # 获取 MinerU 解析结果
        product_md = self.miner_client.extract(file_path)

        # 先保存为 md 文件，再读取纯文本内容（避免 str() 复杂对象导致体积过大）
        md_path = product_md.save_markdown(f"{settings.resources_dir}/{clause_name}.md")
        md_content = Path(md_path).read_text(encoding="utf-8")

        fix_md = self.model.invoke([
            SystemMessage(content=MARKDOWN_OPTIMIZATION_PROMPT),
            HumanMessage(content=md_content),
        ])
        logger.info("Markdown优化完成")
        return fix_md

    def _chunk(self, markdown: str, product: Products)-> tuple[list[ParentChunk], list[Document]]:
        logger.info("开始切分Markdown")
        sections = self.markdown_splitter.split_text(markdown.content)
        # 父切片的容器
        parent_chunks: list[ParentChunk] = []
        # 子切片的容器
        child_chunks: list[Document] = []

        for section in sections:
            section_path = list(section.metadata.values())
            # 构建父切片
            parent = ParentChunk(
                id=uuid4(),
                product_id=product.id,
                content=section.page_content,
                section_path=section_path,
                clause_name=product.clause_name
            )
            parent_chunks.append(parent)

            # 构建子切片
            section.metadata = {
                "parent_id": str(parent.id),
                "product_id": str(product.id),
            }

            child = self.child_splitter.split_documents([section])

            # 给内容拼接一个标题
            child_path_header = "\n".join(section_path) + "\n"
            for c in child:
                c.page_content = child_path_header + c.page_content

            child_chunks.extend(child)
            logger.info("Markdown切分完成")
        return parent_chunks, child_chunks

    def _save_child_chunks(self, product_id: int, child_chunks: list[Document]) -> None:
        logger.info("开始保存子块")
        # Collection存在时，先删除该产品的旧子块
        if self._vector_store.client.has_collection(
            self._vector_store.collection_name
        ):
            self._vector_store.delete(expr=f"product_id == '{product_id}'")
        # 再新增
        self._vector_store.add_documents(child_chunks)
        logger.info("子块保存完成")

    async def _save_parent_chunks(self, product_id: int, parent_chunks: list[ParentChunk]) -> None:
        logger.info("开始保存父块")
        async with AsyncSessionFactory() as session:
            repo = ParentChunkRepository(session)
            async with session.begin():
                await repo.delete_by_product_id(product_id)
                await repo.insurance_batch_create(parent_chunks)
        logger.info("父块保存完成")

    def close(self):
        """关闭mineru连接"""
        self.miner_client.close()
