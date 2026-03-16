# -*- coding: utf-8 -*-
# 测试是否成功，运行命令：python test_embedding.py
# 如果看到 ✅ 成功！ 和一串数字，说明你的云端向量化通道已打通！接下来你的 rag_service.py 就可以正常把 Excel 内容变成向量存入库里了。
# test_embedding.py
# -*- coding: utf-8 -*-
from app.utils.embeddings import get_embeddings

def test_connection():
    print("Initializing cloud Embedding model...")
    try:
        emb = get_embeddings()
        # 使用纯英文避免编码问题
        text = "This is a test text to verify the cloud vector API connection."
        
        print(f"Sending text to cloud: '{text}'")
        
        # embed_query is the standard LangChain method
        vector = emb.embed_query(text)
        
        print("SUCCESS!")
        print(f"Vector length: {len(vector)}")
        print(f"First 5 values: {vector[:5]}")
        
    except Exception as e:
        print(f"FAILED: {e}")
        print("Please check your .env API Key and network connection.")

if __name__ == "__main__":
    test_connection()