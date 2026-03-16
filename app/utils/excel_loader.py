import pandas as pd
from typing import List, Dict
from langchain_core.documents import Document

def load_excel_data(file_path: str, sheet_name: int | str = 0) -> List[Document]:
    """
    读取 Excel 文件并将其转换为 LangChain 的 Document 对象列表。
    
    参数:
        file_path: Excel 文件路径
        sheet_name: 工作表名称或索引 (默认第一个)
    
    返回:
        documents: 包含文本内容和元数据的 Document 列表
    """
    try:
        # 1. 使用 Pandas 读取 Excel
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        
        # 2. 数据清洗：去除空行，填充空值为字符串 "未知" 避免报错
        df = df.dropna(how='all') 
        df = df.fillna("未知")
        
        documents = []
        
        # 3. 遍历每一行，构建文档片段
        # 假设 Excel 结构：每一行是一条独立的知识
        for index, row in df.iterrows():
            # --- 策略 A: 如果明确有 '问题' 和 '答案' 列 ---
            if '问题' in df.columns and '答案' in df.columns:
                content = f"问题: {row['问题']}\n答案: {row['答案']}"
                metadata = {"source": file_path, "row": index, "type": "qa_pair"}
            
            # --- 策略 B: 通用模式 (将整行转为自然语言描述) ---
            else:
                # 将列名和值拼接成一句话，例如："型号: X100, 价格: 500元, 库存: 有"
                # 这样向量检索时更容易匹配到语义
                content_parts = []
                for col in df.columns:
                    val = row[col]
                    if pd.notna(val) and str(val).strip() != "":
                        content_parts.append(f"{col}: {val}")
                
                content = "，".join(content_parts)
                metadata = {"source": file_path, "row": index, "columns": list(df.columns)}
            
            # 创建 Document 对象
            doc = Document(page_content=content, metadata=metadata)
            documents.append(doc)
            
        print(f"✅ 成功从 Excel 加载了 {len(documents)} 条知识片段。")
        return documents

    except Exception as e:
        print(f"❌ 读取 Excel 失败: {e}")
        raise e