# test_retrieve.py
from app.services.rag_service import RAGService

def test_search():
    print("🚀 初始化 RAG 服务...")
    rag = RAGService()
    
    # 替换为你 Excel 里真实存在的一句话
    query = "质量问题运费" 
    # query = "抖音直播怎么留人" 
    
    print(f"🔍 正在检索：'{query}'")
    docs = rag.retrieve(query, k=3)
    
    if not docs:
        print("❌ 检索结果为空！可能是：\n1. 向量库是空的\n2. 问题与内容不匹配\n3. Embedding 模型不一致")
    else:
        print(f"✅ 检索到 {len(docs)} 条结果：")
        for i, doc in enumerate(docs):
            print(f"\n--- 片段 {i+1} (来源: {doc.metadata.get('source')}) ---")
            print(doc.page_content[:200]) # 打印前200字

if __name__ == "__main__":
    test_search()