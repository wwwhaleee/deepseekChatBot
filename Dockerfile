FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY frontend/ ./frontend/
COPY data/ ./data/
COPY start.sh ./
RUN sed -i 's/\r$//' start.sh && chmod +x start.sh
# 这两行分别做了两件事：
# 第 11 行：COPY start.sh ./
# 把本地的 start.sh 复制到镜像里的 /app 目录。
# 第 12 行：RUN sed -i 's/\r$//' start.sh && chmod +x start.sh
# 这里有两个命令，用 && 串在一起：
# sed -i 's/\r$//' start.sh
# 去掉 start.sh 里的 Windows 回车符（CR，\r）
# Windows 换行是 \r\n，Linux/Unix 是 \n
# 如果在 Windows 下编辑过脚本，会有 \r，在 Linux 容器里可能导致报错：bad interpreter: /bin/sh^M
# s/\r$// 表示把每行末尾的 \r 替换成空，保留正常的换行符
# chmod +x start.sh
# 给 start.sh 加上可执行权限（+x），才能用 ./start.sh 运行
# 总结：在 Docker 构建阶段，先把脚本里的 Windows 换行改成 Unix 换行，再把它设为可执行。

ENV PYTHONPATH=/app
EXPOSE 8000 8501
ENV PYTHONPATH=/app
# 在容器里把 PYTHONPATH 环境变量设为 /app
# Python 会在 PYTHONPATH 里的路径查找模块，这样 from app.xxx import ... 才能正确找到 app 包
# 因为项目根是 /app，里面包含 app/ 目录，所以设为 /app 后可以正常导入 app 下的模块
# EXPOSE 8000 8501
# 声明容器会监听 8000 和 8501 端口
# 8000：FastAPI 后端
# 8501：Streamlit 前端
# EXPOSE 只是说明端口用途，不会自动把端口映射到宿主机
# 实际映射需要在 docker run -p 8000:8000 -p 8501:8501 或 docker-compose 中配置

CMD ["./start.sh"]
