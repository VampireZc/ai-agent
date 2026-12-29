from pathlib import Path

from pydantic import Field, computed_field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

# 以当前文件为基准，找向上2级的父目录，也就是项目的根目录
APP_ROOT = Path(__file__).resolve().parents[2]

class EnvSettings(BaseSettings):
    """公共settings，配置.env文件位置"""
    model_config = SettingsConfigDict(
        env_file=(APP_ROOT / ".env",),
        env_file_encoding="utf-8",
        extra="ignore",  # settings中未定义的字段被忽略
    )

class AppSettings(EnvSettings):
    """应用相关设置"""
    name: str = Field(alias="APP_NAME")
    host: str = Field(alias="APP_HOST", default="127.0.0.1")
    port: int = Field(alias="APP_PORT", default=8001)
    debug: bool = Field(alias="APP_DEBUG", default=True, description="是否开启FastAPI的DEBUG模式")
    reload: bool = Field(alias="APP_RELOAD", default=False, description="是否开启FastAPI的RELOAD模式")

class DatabaseSettings(EnvSettings):
    """数据库相关设置"""
    host: str = Field(alias="DB_HOST", default="localhost")
    port: int = Field(alias="DB_PORT", default=5432)
    name: str = Field(alias="DB_NAME", default="insurance")
    user: str = Field(alias="DB_USER", default="insurance")
    password: str = Field(alias="DB_PASSWORD", default="insurance123")
    echo: bool = Field(alias="DB_ECHO", default=False) # 是否开启数据库SQL日志
    pool_size: int = Field(alias="DB_POOL_SIZE", default=5) # 数据库连接池大小
    max_overflow: int = Field(alias="DB_MAX_OVERFLOW", default=10) # 数据库连接池最大溢出数
    pool_recycle: int = Field(alias="DB_POOL_RECYCLE", default=1800) # 数据库连接池回收时间

    # 前置处理
    def build_url(self, scheme: str) -> str:
        # 自动拼接URL路径
        return PostgresDsn.build(
            scheme=scheme,
            host=self.host,
            port=self.port,
            username=self.user,
            password=self.password,
            path=self.name,
        ).encoded_string()

    # 分别定义两种不同连接协议
    @computed_field
    @property
    def url(self) -> str:
        return self.build_url("postgresql+asyncpg")

    @computed_field
    @property
    def checkpoint_url(self) -> str:
        return self.build_url("postgresql")

class JwtSettings(EnvSettings):
    """JWT相关设置"""
    secret_key: str = Field(alias="JWT_SECRET_KEY")
    algorithm: str = Field(alias="JWT_ALGORITHM", default="HS256")
    expire_minutes: int = Field(alias="JWT_EXPIRE_MINUTES", default=60 * 24)

class LLMSettings(EnvSettings):
    """模型相关配置"""
    api_key: str = Field(alias="DEEPSEEK_API_KEY")
    chat_model: str = Field(alias="CHAT_MODEL", default="deepseek-v4-flash")

class LoggingSettings(EnvSettings):
    """日志相关配置"""
    level: str = Field(alias="LOGGING_LEVEL", default="INFO") # 可选值：DEBUG、INFO、WARNING、ERROR、CRITICAL

# 用户相关配置
class UserInfoSettings(EnvSettings):
    u_name: str = Field(alias="USER_NAME")
    u_pass: str = Field(alias="USER_PASSWORD")

# rag相关配置
class RagInfoSettings(EnvSettings):
    miner_token: str = Field(alias="MINER_KEY")

# 阿里云配置
class DashScopeSettings(EnvSettings):
    api_key: str = Field(alias="DASH_SCOPE_API_KEY")
    api_base_url: str = Field(alias="DASH_SCOPE_API_BASE_URL")

#MilVus配置
class MilvusSettings(EnvSettings):
    host: str = Field(alias="MILVUS_HOST", default="localhost")
    port: int = Field(alias="MILVUS_PORT", default=19530)
    name: str = Field(alias="MILVUS_NAME", default="insurance")

    @computed_field
    @property
    def milvus_url(self) -> str:
        return f"http://{self.host}:{self.port}"

class Settings(BaseSettings):
    app: AppSettings = Field(default_factory=AppSettings)
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    user_info: UserInfoSettings = Field(default_factory=UserInfoSettings)
    rag_info: RagInfoSettings = Field(default_factory=RagInfoSettings)
    dash_scope: DashScopeSettings = Field(default_factory=DashScopeSettings)
    milvus: MilvusSettings = Field(default_factory=MilvusSettings)
    jwt: JwtSettings = Field(default_factory=JwtSettings)
    resources_dir: Path = (
        Path(__file__).resolve().parents[2] / "notebooks" / "Day02" / "resources" / "kb"
    )

# 项目启动直接初始化
settings = Settings()