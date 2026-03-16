# app/api/v1/upload.py

import os
import shutil
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse

# 引入我们之前写的工具和服务
from app.utils.excel_loader import load_excel_data
from app.services.rag_service import RAGService
from app.config import get_settings

router = APIRouter()
settings = get_settings()

# 确保上传目录存在
# UPLOAD_DIR = "data/raw"
# os.makedirs(UPLOAD_DIR, exist_ok=True)
UPLOAD_DIR = settings.upload_folder if hasattr(settings, 'upload_folder') else "./data/raw"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_knowledge_base(file: UploadFile = File(...)):
    """
    上传知识库文件接口
    支持格式: .xlsx, .xls
    流程: 
    1. 验证文件类型
    2. 保存文件到本地临时目录
    3. 调用 Excel 加载器解析数据
    4. 调用 RAG 服务进行向量化并存入 ChromaDB
    5. 返回处理结果
    """
    print('upload_knowledge_base:', file)
    # 1. 验证文件类型
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400, 
            detail=f"不支持的文件格式 '{file.filename}'。仅支持 Excel 文件 (.xlsx, .xls)"
        )
    
    # 2. 保存文件到本地临时目录    
    safe_filename = file.filename.replace(" ", "_").replace("/", "_")
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    
    print(f"📥 正在接收文件: {safe_filename}")
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件保存失败: {str(e)}")
    
    # 3. 解析 Excel 数据
    print(f"🚀 开始解析文件: {file.filename}")
    try:
        documents = load_excel_data(file_path)
        if not documents:
            raise HTTPException(status_code=400, detail="Excel 文件中未提取到有效数据，请检查格式。")
    except Exception as e:
        # 解析失败则删除临时文件
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"解析 Excel 失败: {str(e)}")
    
    # 4. 调用 RAG 服务进行向量化和存储
    print(f"🧠 开始向量化并存储 {len(documents)} 条数据...")
    try:
        rag_service = RAGService()
        # 这里会调用云端 Embedding API，可能需要几秒钟
        count = rag_service.ingest_documents(documents)
        
        # 可选：处理完成后删除原始上传文件以节省空间，或者保留它
        # os.remove(file_path) 
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "知识库更新成功",
                "filename": file.filename,
                "chunks_count": count,
                "status": "success"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"向量入库失败: {str(e)}")

@router.post("/clear")
async def clear_knowledge_base():
    """清空向量知识库（仅删除向量库内容，不影响已上传的原始文件）"""
    try:
        rag_service = RAGService()
        deleted_count = rag_service.clear_vector_store()
        return JSONResponse(
            status_code=200,
            content={
                "message": "知识库已清空",
                "deleted_count": deleted_count,
                "status": "success"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清空知识库失败: {str(e)}")


@router.get("/list")
async def list_files():
    """列出已上传的知识库文件"""
    if not os.path.exists(UPLOAD_DIR):
        return {"files": []}
    
    files = [f for f in os.listdir(UPLOAD_DIR) if f.endswith(('.xlsx', '.xls'))]
    return {"files": files}