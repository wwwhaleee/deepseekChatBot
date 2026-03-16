from langchain_openai import OpenAIEmbeddings
from app.config import get_settings

def get_embeddings():
    """
    工厂函数：根据配置返回正确的云端 Embedding 模型实例。
    支持 SiliconFlow (BGE-M3) 和 Zhipu AI。
    """
    settings = get_settings()
    provider = settings.embedding_provider.lower()
    
    print(f"🚀 正在初始化 Embedding 模型... 提供商: {provider}")

    if provider == "siliconflow":
        # --- 方案 A: SiliconFlow (推荐，BGE-M3 模型) ---
        api_key = settings.siliconflow_api_key
        base_url = settings.siliconflow_base_url
        model_name = settings.embedding_model_name
        
        if not api_key:
            raise ValueError(
                "配置错误: embedding_provider='siliconflow' 但 SILICONFLOW_API_KEY 为空。\n"
                "请在 .env 文件中设置 SILICONFLOW_API_KEY，或去 https://cloud.siliconflow.cn/ 注册获取。"
            )
            
        return OpenAIEmbeddings(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=base_url,
            # BGE-M3 默认维度是 1024，也可以不传让库自动识别
            dimensions=1024, 
            check_embedding_ctx_length=False # 禁用长度检查，让模型自动处理长文本截断
        )

    elif provider == "zhipu":
        # --- 方案 B: 智谱 AI (备选) ---
        api_key = settings.zhipu_api_key
        # 智谱的 Base URL 通常固定，或者你可以在 config 里加一个 zhipu_base_url
        base_url = "https://open.bigmodel.cn/api/paas/v4" 
        model_name = "embedding-2"
        
        if not api_key:
            raise ValueError(
                "配置错误: embedding_provider='zhipu' 但 ZHIPU_API_KEY 为空。\n"
                "请在 .env 文件中设置 ZHIPU_API_KEY。"
            )
            
        return OpenAIEmbeddings(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=base_url
        )

    else:
        # --- 默认/其他 ---
        raise ValueError(
            f"不支持的 Embedding 提供商: '{provider}'。\n"
            "目前仅支持: 'siliconflow', 'zhipu'。\n"
            "请检查 .env 中的 EMBEDDING_PROVIDER 配置。"
        )