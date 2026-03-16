# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import chat      # 你之前的聊天接口
from app.api.v1 import upload    # [新增] 导入上传接口

app = FastAPI(title="DeepSeek RAG Chatbot")

# 配置 CORS (允许前端跨域)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境请指定具体域名
    allow_methods=["*"],
    allow_headers=["*"],
)

# [新增] 注册上传路由
app.include_router(upload.router, prefix="/api/v1/upload", tags=["Knowledge Base"])
# 注册聊天路由
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])

@app.get("/")
def read_root():
    return {
        "status": "running", 
        "message": "DeepSeek RAG Service is ready!",
        "endpoints": {
            "upload": "/api/v1/upload/upload",
            "chat": "/api/v1/chat/stream"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)