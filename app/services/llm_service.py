"""封装 DeepSeek API 调用 (流式/非流式)"""

from openai import OpenAI
from app.config import get_settings


class LLMService:
    """DeepSeek LLM 服务"""

    def __init__(self):
        settings = get_settings()
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
        self.model = settings.llm_model_name

    def chat(self, messages: list[dict], stream: bool = False):
        """调用聊天接口"""
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=stream,
        )
        return resp
