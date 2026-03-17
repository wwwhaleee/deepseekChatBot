#!/bin/sh
# 同时启动 FastAPI 后端与 Streamlit 前端

# 后台启动 FastAPI
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
UVICORN_PID=$!

# 等待后端就绪
sleep 2

# 前台启动 Streamlit（作为主进程，接收信号）
exec streamlit run frontend/streamlit_app.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --server.fileWatcherType none \
  --browser.gatherUsageStats false
