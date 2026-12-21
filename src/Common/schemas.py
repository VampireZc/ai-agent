from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")

class BaseSchema(BaseModel):
    """基础转换类"""
    model_config = ConfigDict(from_attributes=True)

class PageResult(BaseSchema, Generic[T]):
    """统一分页返回结构"""
    total: int
    items: list[T]
    page: int
    page_size: int

