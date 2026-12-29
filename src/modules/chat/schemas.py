from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from src.common.schemas import BaseSchema


# 请求参数
class chat_dto(BaseSchema):
    title: str = Field(default="新会话", min_length=1, max_length=100)

    @field_validator("title", mode="before")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        return value.strip()

#响应参数
class chat_vo(BaseSchema):
    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime

# 历史消息参数
class chat_his_response(BaseSchema):
    role: Literal["user", "assistant"]
    content: str

class chat_response(BaseSchema):
    thread_id: UUID
    messages: list[chat_his_response]
