from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""
    # 基础配置
    APP_NAME: str = "品牌营销AI工具"
    DEBUG: bool = True
    
    # 数据库配置（本地SQLite，后续可换MySQL）
    DATABASE_URL: str = "sqlite:///./brand_ai.db"
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天
    
    # AI配置
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/v1/chat/completions"
    TONGYI_API_KEY: str = ""
    TONGYI_API_URL: str = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    
    # Kimi (Moonshot AI) 配置
    KIMI_API_KEY: str = ""
    KIMI_API_URL: str = "https://api.moonshot.cn/v1/chat/completions"
    
    # 默认使用模型 (deepseek / tongyi / kimi)
    DEFAULT_AI_MODEL: str = "kimi"
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
