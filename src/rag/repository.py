import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.expression import delete

from src.core.logger import get_logger
from src.rag.models import RagParentChunk
from .models import ParentChunk

logger = get_logger(__name__)


class ParentChunkRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # 其它资料入库
    async def batch_create(self, chunks: list[dict]) -> list[RagParentChunk]:
        """批量创建父切片"""
        instances = [
            RagParentChunk(
                id=chunk["id"],
                content=chunk["content"],
                section_path=chunk["parent_path"],
            )
            for chunk in chunks
        ]
        self.session.add_all(instances)
        await self.session.commit()
        logger.info("批量创建父切片成功", count=len(instances))
        return instances

    async def get_by_id(self, chunk_id: uuid.UUID) -> RagParentChunk | None:
        """按 ID 查询父切片"""
        result = await self.session.execute(
            select(RagParentChunk).where(RagParentChunk.id == chunk_id)
        )
        return result.scalar_one_or_none()

    async def get_by_ids(self, chunk_ids: list[uuid.UUID]) -> Sequence[RagParentChunk]:
        """按多个 ID 批量查询父切片"""
        result = await self.session.execute(
            select(RagParentChunk).where(RagParentChunk.id.in_(chunk_ids))
        )
        return result.scalars().all()

    async def insurance_batch_create(self, chunks: list[ParentChunk]):
        """批量创建保险父切片"""
        self.session.add_all(chunks)
        logger.info("批量创建保险父切片成功", count=len(chunks))
        await self.session.commit()

    async def delete_by_product_id(self, product_id: int):
        await self.session.execute(
            delete(ParentChunk).where(ParentChunk.product_id == product_id)
        )

    async def insurance_get_by_id(self, chunk_id: uuid.UUID) -> ParentChunk | None:
        """按 ID 查询保险父切片"""
        chunk = await self.session.execute(
            select(ParentChunk).where(ParentChunk.id == chunk_id)
        )
        return chunk.scalar_one_or_none()

    async def insurance_get_by_ids(self, chunk_ids: list[uuid.UUID]) -> Sequence[ParentChunk]:
        """按多个 ID 批量查询保险父切片"""
        result = await self.session.execute(
            select(ParentChunk).where(ParentChunk.id.in_(chunk_ids))
        )
        return result.scalars().all()
