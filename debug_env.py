# debug_env.py
import os
from dotenv import load_dotenv

# 尝试手动加载根目录的 .env
# 注意：这里需要根据你实际运行脚本的位置调整路径
load_dotenv() 

print("🔍 检查环境变量:")
print(f"SILICONFLOW_API_KEY: {os.getenv('SILICONFLOW_API_KEY', '❌ 未找到')}")
print(f"EMBEDDING_PROVIDER: {os.getenv('EMBEDDING_PROVIDER', '❌ 未找到')}")
print(f"当前工作目录: {os.getcwd()}")