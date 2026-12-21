from decimal import Decimal

from pydantic import field_validator

from src.Common.schemas import BaseSchema


class ProductResponse(BaseSchema):
    name: str
    clause_name: str
    category: str
    insurer: str
    image_url: str
    description: str
    min_premium: Decimal | None
    max_premium: Decimal | None
    target_group: str | None
    highlights: list[str]
    status: str

    # 把category的去掉空格再赋值
    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls,value: str) -> str:
        return value.strip()