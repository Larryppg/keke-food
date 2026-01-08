# 科科今天吃什么 - Docker 部署文件
# 基于 Python 3.11

FROM python:3.11-slim

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DJANGO_SETTINGS_MODULE=keke_food.settings_prod
ENV PORT=8000

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建必要目录
RUN mkdir -p logs staticfiles media

# 收集静态文件
RUN python manage.py collectstatic --noinput

# 暴露端口（Railway 会自动设置 PORT 环境变量）
EXPOSE $PORT

# 启动命令 - 使用 shell 形式以支持环境变量替换
CMD gunicorn keke_food.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120
