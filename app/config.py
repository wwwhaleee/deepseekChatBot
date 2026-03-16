import os
from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

# 获取项目根目录 (假设 config.py 在 app/ 目录下)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_FILE_PATH = os.path.join(BASE_DIR, ".env")
class Settings(BaseSettings):
    """
    应用配置管理
    优先从 .env 文件读取，其次从环境变量读取
    """
    
    # --- 基础配置 ---
    app_name: str = "DeepSeek RAG Chatbot"
    debug: bool = True
    
    # --- DeepSeek LLM 配置 (用于生成回答) ---
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    llm_model_name: str = "deepseek-chat"  # 或者 deepseek-coder
    
    # --- Embedding 配置 (用于向量化，推荐 SiliconFlow) ---
    # 指定提供商: 'siliconflow' (推荐), 'zhipu', 'openai'
    embedding_provider: str = "siliconflow"
    
    # SiliconFlow 配置 (BGE-M3 模型)
    siliconflow_api_key: str = ""
    siliconflow_base_url: str = "https://api.siliconflow.cn/v1"
    embedding_model_name: str = "BAAI/bge-m3"
    
    # 智谱 AI 配置 (备选)
    zhipu_api_key: str = ""
    
    # --- 向量数据库配置 ---
    # 本地存储路径，相对路径或绝对路径均可
    vector_store_path: str = "./data/vector_store"
    
    # --- 文件上传配置 ---
    upload_folder: str = "./data/raw"
    max_upload_size_mb: int = 10  # 限制上传文件大小
    
    # --- 其他可选配置 ---
    # 如果需要使用 Redis 做记忆，可以加在这里
    redis_url: Optional[str] = None

    # --- 新增/修改 model_config ---
    model_config = SettingsConfigDict(
        env_file=ENV_FILE_PATH,  # 【强制指定】绝对路径
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
@lru_cache()
def get_settings() -> Settings:
    """
    单例模式获取配置对象
    使用 lru_cache 确保配置只加载一次，提高性能
    """
    return Settings()