from decimal import Decimal

from pydantic import field_validator

from src.common.schemas import BaseSchema


class ProductResponse(BaseSchema):
    id: int
    name: str
    clause_name: str
    category: str
    insurer: str
    image_url: str | None = None
    description: str | None = None
    min_premium: Decimal | None
    max_premium: Decimal | None
    target_group: str | None
    highlights: list[str] | None
    status: str

    # 把category的去掉空格再赋值
    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls,value: str) -> str:
        return value.strip()