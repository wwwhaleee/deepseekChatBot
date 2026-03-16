import streamlit as st
import requests
import time
import json
import os

# --- 配置后端地址 ---
# 请确保这里与你的 uvicorn 启动地址一致
API_BASE_URL = "http://127.0.0.1:8000/api/v1"
UPLOAD_URL = f"{API_BASE_URL}/upload/upload"
CHAT_URL = f"{API_BASE_URL}/chat/stream"
CLEAR_KB_URL = f"{API_BASE_URL}/upload/clear" 

# 页面配置
st.set_page_config(
    page_title="DeepSeek 智能客服", 
    page_icon="🤖", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 初始化会话状态 (Session State) ---
if "messages" not in st.session_state:
    st.session_state.messages = []

if "upload_success" not in st.session_state:
    st.session_state.upload_success = False

if "upload_count" not in st.session_state:
    st.session_state.upload_count = 0

if "show_clear_confirm" not in st.session_state:
    st.session_state.show_clear_confirm = False

# --- 侧边栏：知识库管理 ---
with st.sidebar:
    st.header("📚 知识库管理")

    # 清空成功的一次性提示
    if st.session_state.get("clear_success_msg"):
        st.success(st.session_state.clear_success_msg)
        del st.session_state["clear_success_msg"]
    
    # 1. 显示成功提示 (如果之前上传过)
    if st.session_state.upload_success:
        st.success(f"✅ 成功导入 {st.session_state.upload_count} 条知识片段！")
        st.info("💡 现在您可以直接在右侧提问了。")
        
        if st.button("关闭提示并清空上传记录", key="clear_upload_msg"):
            st.session_state.upload_success = False
            st.session_state.upload_key += 1  # 改变 key 以重置上传组件
            st.rerun() # 这里 rerun 是为了刷新侧边栏 UI，不会丢聊天记录（因为聊天记录在 session_state 里）
        
        st.divider()
    
    st.markdown("上传 Excel 文件以更新机器人知识。")
    
    # 2. 【关键修改】初始化/增加上传组件的唯一键计数器
    if "upload_key" not in st.session_state:
        st.session_state.upload_key = 0
    
    # 3. 使用动态 key 渲染上传组件
    # 只要 st.session_state.upload_key 发生变化，这个上传框就会重置（变为 None）
    uploaded_file = st.file_uploader(
        "选择 Excel 文件", 
        type=["xlsx", "xls"], 
        label_visibility="collapsed",
        key=f"uploader_{st.session_state.upload_key}" 
    )
    
    # 4. 清空知识库（二次确认）
    if st.session_state.show_clear_confirm:
        st.warning("⚠️ 确定要清空知识库吗？清空后需重新上传 Excel 才能继续问答。")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ 确认清空", type="primary", key="confirm_clear_btn"):
                try:
                    r = requests.post(CLEAR_KB_URL, timeout=10)
                    if r.status_code == 200:
                        data = r.json()
                        st.session_state.show_clear_confirm = False
                        st.session_state.clear_success_msg = f"✅ 知识库已清空（共删除 {data.get('deleted_count', 0)} 条记录）"
                        st.rerun()
                    else:
                        st.error(f"清空失败: {r.text}")
                except Exception as e:
                    st.error(f"请求失败: {str(e)}")
        with col2:
            if st.button("❌ 取消", key="cancel_clear_btn"):
                st.session_state.show_clear_confirm = False
                st.rerun()
    else:
        if st.button("🗑️ 清空知识库", key="clear_kb_btn"):
            st.session_state.show_clear_confirm = True
            st.rerun()

    st.divider()

    # 5. 处理上传逻辑
    if uploaded_file is not None:
        with st.spinner("🔄 正在解析并向量化数据..."):
            try:
                files = {"file": uploaded_file}
                response = requests.post(UPLOAD_URL, files=files, timeout=60)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # 更新状态
                    st.session_state.upload_success = True
                    st.session_state.upload_count = data.get('chunks_count', 0)
                    
                    # 【核心技巧】上传成功后，立即增加 key 值
                    # 这会导致下一次脚本运行时，st.file_uploader 的 key 变了，从而自动清空文件选中状态
                    st.session_state.upload_key += 1
                    
                    time.sleep(0.5)
                    # 此时不要 rerun，让脚本自然结束。
                    # 下一次用户操作（如聊天）触发重跑时，uploaded_file 就会变成 None，不会再重复上传。
                    
                else:
                    st.error(f"❌ 上传失败: {response.text}")
                    
            except Exception as e:
                st.error(f"❌ 发生错误: {str(e)}")
            
            # 清空文件选择器，防止重复触发（通过设置 key 强制重置比较麻烦，这里依靠逻辑控制）
            # Streamlit 的文件上传器在脚本重跑时会自动重置，但因为我们禁用了 rerun，
            # 用户需要手动重新选择或刷新浏览器来再次上传同一个文件（这是预期行为）

# --- 主界面：聊天窗口 ---
st.title("🤖 DeepSeek 智能客服助手")
st.markdown("基于 **RAG** 架构，回答严格依据上传的知识库内容。")

# 显示历史消息
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        # 如果有来源信息，显示在折叠框中
        if "sources" in message and message["sources"]:
            with st.expander("🔍 查看参考来源", expanded=False):
                for i, source in enumerate(message["sources"]):
                    source_name = source.get('source', '未知文件')
                    # 提取文件名
                    if isinstance(source_name, str) and '\\' in source_name:
                        source_name = source_name.split('\\')[-1]
                    elif isinstance(source_name, str) and '/' in source_name:
                        source_name = source_name.split('/')[-1]
                        
                    row_info = source.get('row', '-')
                    st.caption(f"**来源 {i+1}**: `{source_name}` (行: {row_info})")
                    st.text(source["content"][:300] + ("..." if len(source["content"]) > 300 else ""))

# 处理用户输入
if prompt := st.chat_input("请输入您的问题..."):
    # 1. 显示用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. 生成助手回复
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        sources_data = []
        
        try:
            # 发起流式请求
            with requests.post(CHAT_URL, json={"query": prompt, "stream": True}, stream=True, timeout=60) as r:
                r.raise_for_status()
                
                # 解析 SSE 流
                for line in r.iter_lines():
                    if line:
                        decoded_line = line.decode("utf-8")
                        if decoded_line.startswith("data: "):
                            try:
                                data = json.loads(decoded_line[6:])
                                
                                # 处理内容片段
                                if "content" in data and data["content"]:
                                    full_response += data["content"]
                                    message_placeholder.markdown(full_response + "▌")
                                
                                # 处理来源信息 (可能在最后一个包中)
                                if "sources" in data and data["sources"]:
                                    sources_data = data["sources"]
                                    
                            except json.JSONDecodeError:
                                continue
            
            # 显示最终结果
            message_placeholder.markdown(full_response)
            
            # 显示来源折叠框
            if sources_data:
                with st.expander("🔍 查看参考来源", expanded=False):
                    for i, source in enumerate(sources_data):
                        source_name = source.get('source', '未知文件')
                        if isinstance(source_name, str) and '\\' in source_name:
                            source_name = source_name.split('\\')[-1]
                        elif isinstance(source_name, str) and '/' in source_name:
                            source_name = source_name.split('/')[-1]
                            
                        row_info = source.get('row', '-')
                        st.caption(f"**来源 {i+1}**: `{source_name}` (行: {row_info})")
                        st.text(source["content"])
            
            # 存入历史消息
            st.session_state.messages.append({
                "role": "assistant", 
                "content": full_response,
                "sources": sources_data
            })
            
        except requests.exceptions.ConnectionError:
            st.error("❌ 无法连接后端服务。请检查后端是否运行。")
            # 降级处理：尝试非流式请求（如果后端支持）
            try:
                resp = requests.post(CHAT_URL.replace("/stream", ""), json={"query": prompt, "stream": False}, timeout=30)
                if resp.status_code == 200:
                    data = resp.json()
                    ans = data.get("answer", "无回答")
                    st.markdown(ans)
                    st.session_state.messages.append({"role": "assistant", "content": ans})
            except:
                pass
        except Exception as e:
            st.error(f"请求出错: {str(e)}")