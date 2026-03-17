# DeepSeek RAG Chatbot

基于 DeepSeek API 与 RAG（检索增强生成）的智能问答系统，支持 PDF 文档解析与向量检索。

## 项目结构

```
deepseek-rag-chatbot/
├── app/                 # 核心应用代码
│   ├── main.py          # FastAPI 入口
│   ├── config.py        # 配置管理
│   ├── models/          # 数据模型
│   ├── services/        # 业务逻辑 (LLM, RAG, 记忆)
│   ├── utils/           # 工具 (PDF, 分块, 嵌入)
│   └── api/             # API 路由
├── data/                # 数据存储
│   ├── raw/             # 原始文件
│   ├── processed/       # 处理后文件
│   └── vector_store/    # 向量数据库
├── tests/               # 单元测试
└── frontend/            # Streamlit 演示界面
```

## 快速开始

### 1. 环境准备

```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. 配置

复制 `.env.example` 为 `.env`，填入你的 DeepSeek API Key：

```bash
copy .env.example .env
```

### 3. 启动后端

```bash
# uvicorn app.main:app --reload
# 确保在虚拟环境中
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 启动前端

```bash
# 确保在同一个虚拟环境中
streamlit run frontend/streamlit_app.py
```

## API 文档

启动后端后访问：http://localhost:8000/docs

## Docker 部署

```bash
docker-compose up -d
```

## License

MIT

# Question
请先确认这些事项
1. 映射 8501 端口
docker run 需要同时映射 8000 和 8501：
docker run -d --name deepseek-app -p 8000:8000 -p 8501:8501 --env-file .env -v ${PWD}/data:/app/data deepseekchatbot:v1
如果只写了 -p 8000:8000，8501 不会被映射到宿主机。
2. 重新构建并启动
docker rm -f deepseek-backend 2>$nulldocker build -t deepseekchatbot:v1 .docker run -d --name deepseek-app -p 8000:8000 -p 8501:8501 --env-file .env -v ${PWD}/data:/app/data deepseekchatbot:v1
3. 查看启动日志
docker logs -f deepseek-app
确认 Streamlit 是否正常启动，是否有报错。
如果用 docker-compose，端口已经配置为 8000 和 8501：
docker-compose up -d --build
然后访问 http://localhost:8501。如仍无法访问，请贴一下 docker logs deepseek-app 的完整输出。
