"""核心 RAG 逻辑：检索 + 重排序 + 提示词构建 + 文件摄入"""

from typing import List, Tuple, Generator
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 假设这些是你已经实现的模块
from app.services.llm_service import LLMService
from app.utils.embeddings import get_embeddings 
from app.config import get_settings

class RAGService:
    """RAG 检索与生成服务"""

    def __init__(self):
        self.settings = get_settings()
        
        # 【关键点 1】确保 get_embeddings() 返回的是云端 API 封装的对象
        # 而不是本地模型对象
        self.embeddings = get_embeddings()
        
        self.vector_store = Chroma(
            persist_directory=self.settings.vector_store_path,
            embedding_function=self.embeddings,
        )
        
        self.llm = LLMService()
        # 初始化分块器，用于处理长文本（Excel行如果很长也需要切分）
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

    def ingest_documents(self, documents: List[Document]):
        """
        将文档切片并存入向量库 (支持批量处理，避免 API 限制)
        :param documents: LangChain Document 列表
        """
        if not documents:
            raise ValueError("文档列表为空")
        
        # 1. 文本切分
        split_docs = self.text_splitter.split_documents(documents)
        total_count = len(split_docs)
        print(f"📝 文本切分完成，共 {total_count} 个片段。")
        
        # 2. 【关键修改】分批存入向量库
        # 大多数 Embedding API 限制 batch size 为 64 或 128，这里设为 64 以确保安全
        BATCH_SIZE = 64 
        
        for i in range(0, total_count, BATCH_SIZE):
            batch_docs = split_docs[i : i + BATCH_SIZE]
            current_batch = i // BATCH_SIZE + 1
            total_batches = (total_count + BATCH_SIZE - 1) // BATCH_SIZE
            
            print(f"🚀 正在处理第 {current_batch}/{total_batches} 批 (片段 {i+1}-{min(i+BATCH_SIZE, total_count)})...")
            
            try:
                self.vector_store.add_documents(batch_docs)
            except Exception as e:
                print(f"❌ 第 {current_batch} 批入库失败: {e}")
                raise e
        
        print(f"✅ 所有 {total_count} 个片段已成功存入向量库！")
        return total_count

    def clear_vector_store(self) -> int:
        """清空向量库中所有文档，返回被删除的数量"""
        try:
            coll = self.vector_store._collection
            # 获取所有 id 后批量删除
            result = coll.get(include=[], limit=100000)
            ids = result.get("ids") or []
            if ids:
                coll.delete(ids=ids)
                print(f"🗑️ 已清空向量库，共删除 {len(ids)} 条记录。")
            return len(ids)
        except Exception as e:
            print(f"❌ 清空向量库失败: {e}")
            raise

    def retrieve(self, query: str, k: int = 8, filter_dict: dict = None) -> List[Document]:
        """检索相关文档（多文件时增大 k 提高命中新上传内容的概率）"""
        return self.vector_store.similarity_search(query, k=k, filter=filter_dict)

    def _build_prompt(self, query: str, docs: List[Document]) -> str:
        """构建 RAG 提示词：仅基于用户上传的知识库（Excel）作答"""
        if not docs:
            return f"""你只能根据用户上传的知识库（Excel 文件）回答问题。当前未检索到任何知识库内容。
问题：{query}
请回答：抱歉，当前知识库中暂无相关参考资料，无法回答该问题。"""

        context_parts = []
        for i, doc in enumerate(docs):
            source = doc.metadata.get("source", "未知来源")
            content = doc.page_content
            context_parts.append(f"[资料 {i+1} - 来源: {source}]\n{content}")
        context = "\n\n".join(context_parts)

        return f"""你是一名仅基于「用户上传的知识库」作答的客服助手。知识库内容来自用户上传的 Excel 文件，这是你回答问题的唯一依据。

规则：
1. 只允许根据下方【知识库内容】作答，禁止使用训练数据或其他外部知识。
2. 若知识库中没有与问题相关的信息，必须且仅回答：“抱歉，根据现有资料无法找到该问题的答案。”
3. 回答需简洁、准确，且每一条结论都要能在知识库中找到对应依据。

【知识库内容】（来自用户上传的 Excel）：
{context}

【用户问题】：{query}

【回答】："""

    def answer(self, query: str, stream: bool = False) -> Tuple:
        """
        检索并生成回答
        :return: (回答内容/生成器, 来源列表)
        """
        # 1. 检索
        docs = self.retrieve(query)
        
        # 2. 构建 Prompt
        prompt = self._build_prompt(query, docs)
        messages = [{"role": "user", "content": prompt}]
        
        # 3. 准备来源信息 (用于前端展示引用)
        sources = [
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source", "unknown"),
                "row": doc.metadata.get("row", "N/A")
            } 
            for doc in docs
        ]
        
        # 4. 调用 LLM
        if stream:
            # 流式模式下，返回生成器和来源
            # 注意：FastAPI 端需要专门处理这个生成器
            return self.llm.chat(messages, stream=True), sources
        else:
            # 非流式模式
            response = self.llm.chat(messages, stream=False)
            # 兼容不同 SDK 的返回结构，这里假设是 OpenAI 兼容格式
            content = response.choices[0].message.content
            return content, sources