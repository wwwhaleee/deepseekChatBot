# app/api/v1/chat.py
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import json
from app.services.rag_service import RAGService

router = APIRouter()
rag_service = RAGService()

class ChatRequest(BaseModel):
    query: str
    stream: bool = True

def generate_stream(query: str):
    """生成器：RAG 检索 + 流式 LLM 响应"""
    # 使用 rag_service.answer 进行向量检索 + 构建 RAG 提示 + 流式生成
    generator, sources = rag_service.answer(query, stream=True)

    for chunk in generator:
        content = chunk.choices[0].delta.content
        if content:
            data = {"content": content, "is_final": False}
            yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

    final_data = {"content": "", "is_final": True, "sources": sources}
    yield f"data: {json.dumps(final_data, ensure_ascii=False)}\n\n"

@router.post("/stream")
async def chat_stream(request: ChatRequest):
    if request.stream:
        return StreamingResponse(
            generate_stream(request.query),
            media_type="text/event-stream"
        )
    else:
        # 非流式逻辑
        answer, sources = rag_service.answer(request.query, stream=False)
        return {"answer": answer, "sources": sources}