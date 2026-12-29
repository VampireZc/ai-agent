# 册请求参数
from src.common.schemas import BaseSchema

# 注册前端请求参数
class register_frontend_dto(BaseSchema):
    username: str
    password: str

# 注册请求参数
class register_dto(register_frontend_dto):
    email: str
    password_hash: str
    display_name: str
    status: str


# 登录的响应参数
class login_response_vo(BaseSchema):
    access_token: str
    token_type: str

