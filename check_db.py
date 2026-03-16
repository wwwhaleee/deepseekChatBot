import os
import sys

# 1. 获取当前脚本的绝对路径
script_path = os.path.abspath(__file__)
# 2. 获取脚本所在的目录 (即项目根目录)
project_root = os.path.dirname(script_path)

# 3. 【暴力】直接将项目根目录加入 sys.path 的最前面
if project_root not in sys.path:
    sys.path.insert(0, project_root)

print(f"💡 当前项目根目录已设为: {project_root}")
print(f"💡 正在检查该目录下是否有 'app' 文件夹...")
if os.path.exists(os.path.join(project_root, 'app')):
    print("✅ 发现 'app' 文件夹，尝试导入...")
else:
    print("❌ 未在当前目录下发现 'app' 文件夹！请确认脚本位置是否正确。")
    sys.exit(1)

# 4. 现在尝试导入
try:
    from app.config import Settings
    print("✅ 配置加载成功！")
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    print("💡 提示：请检查 app/__init__.py 和 app/core/__init__.py 是否存在。")
    sys.exit(1)

from langchain_chroma import Chroma

def check_vector_store():
    db_path = "./data/vector_store"
    # 转换为绝对路径以防万一
    if not os.path.isabs(db_path):
        db_path = os.path.join(project_root, db_path)
        
    print(f"🔍 检查向量库路径: {db_path}")
    
    if not os.path.exists(db_path):
        print("❌ 错误：向量库文件夹不存在！")
        return

    try:
        from app.utils.embeddings import get_embeddings
        # 使用与 RAG 相同的 embedding 模型
        embed_func = get_embeddings()
        
        print("⏳ 正在加载向量库 (这可能需要几秒)...")
        db = Chroma(
            persist_directory=db_path,
            embedding_function=embed_func
        )
        
        count = db._collection.count()
        print(f"✅ 向量库加载成功！当前共有 {count} 个数据片段。")
        
        if count == 0:
            print("⚠️ 警告：数据库是空的！上传可能未生效。")
        else:
            print("🧪 尝试检索测试...")
            results = db.similarity_search("测试", k=1)
            if results:
                print(f"📄 样本内容预览: {results[0].page_content[:100]}...")
                print(f"🏷️ 样本元数据: {results[0].metadata}")
            else:
                print("⚠️ 检索测试返回空结果（即使库里有数据）。")
                
    except Exception as e:
        print(f"❌ 运行时错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_vector_store()