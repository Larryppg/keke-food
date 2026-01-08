# 🚀 科科今天吃什么 - 部署指南

## 📋 部署前准备

### 1. 获取 DeepSeek API Key

1. 访问 [DeepSeek 开放平台](https://platform.deepseek.com/)
2. 注册/登录账号
3. 在控制台创建 API Key
4. 复制 API Key 备用

### 2. 配置环境变量

```bash
# 复制配置文件
cp env.example.txt .env

# 编辑配置
nano .env  # 或使用其他编辑器
```

**必须配置的变量：**

```bash
# Django 密钥（必须修改！）
DJANGO_SECRET_KEY=your-random-secret-key

# 允许的域名
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# DeepSeek API
LLM_API_KEY=your-deepseek-api-key
```

---

## 🐳 方式一：Docker 部署（推荐）

最简单的部署方式，适合快速上线。

### 步骤

```bash
# 1. 配置环境变量
cp env.example.txt .env
nano .env

# 2. 启动服务
docker-compose up -d

# 3. 创建管理员账户
docker exec -it keke-food-web python manage.py createsuperuser

# 4. 访问
# 前端: http://localhost:8000
# 后台: http://localhost:8000/admin
```

### 常用命令

```bash
# 查看日志
docker-compose logs -f

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 更新部署
git pull
docker-compose up -d --build
```

---

## 🖥️ 方式二：手动部署

适合有服务器管理经验的用户。

### 1. 环境准备

```bash
# 安装 Python 3.10+
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# 克隆代码
git clone <your-repo-url> keke-food
cd keke-food

# 创建虚拟环境
python3.11 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp env.example.txt .env
nano .env
```

### 3. 初始化数据库

```bash
# 数据库迁移
python manage.py migrate

# 创建管理员
python manage.py createsuperuser

# 收集静态文件
python manage.py collectstatic --noinput
```

### 4. 启动服务

```bash
# 使用 Gunicorn
gunicorn keke_food.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 2 \
    --daemon
```

### 5. 配置 Nginx

```bash
sudo nano /etc/nginx/sites-available/keke-food
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /path/to/keke-food/staticfiles/;
    }

    location /media/ {
        alias /path/to/keke-food/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/keke-food /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## 🔧 配置说明

### DeepSeek API 配置

```bash
# .env 文件
LLM_API_KEY=sk-xxxxxxxxxxxx          # API 密钥
LLM_API_URL=https://api.deepseek.com/v1/chat/completions
LLM_MODEL_BASIC=deepseek-chat        # 基础模型
LLM_MODEL_ADVANCED=deepseek-chat     # 高级模型（VIP）
```

### 微信登录配置（可选）

```bash
# .env 文件
WECHAT_APP_ID=wx1234567890           # 微信开放平台 AppID
WECHAT_APP_SECRET=xxxxxxxxxx         # AppSecret
WECHAT_REDIRECT_URI=https://your-domain.com/auth/wechat/callback/
```

配置步骤：
1. 登录 [微信开放平台](https://open.weixin.qq.com/)
2. 创建网站应用
3. 获取 AppID 和 AppSecret
4. 配置授权回调域名

---

## ☁️ 云平台部署

### 阿里云/腾讯云轻量服务器

1. 购买轻量应用服务器（2核4G 约 ¥50-100/月）
2. SSH 连接服务器
3. 按照「手动部署」步骤操作
4. 配置域名和 HTTPS

### Railway / Render

1. Fork 本项目到你的 GitHub
2. 在平台上连接 GitHub 仓库
3. 设置环境变量
4. 一键部署

---

## 📊 监控与维护

### 查看日志

```bash
# Docker
docker-compose logs -f web

# 手动部署
tail -f logs/error.log
```

### 备份数据库

```bash
# 手动备份
cp db.sqlite3 db.sqlite3.backup.$(date +%Y%m%d)

# 定时备份（crontab）
0 2 * * * cp /path/to/db.sqlite3 /path/to/backups/db.$(date +\%Y\%m\%d).sqlite3
```

### 更新部署

```bash
git pull origin main
docker-compose up -d --build

# 或手动部署
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
./deploy.sh restart
```

---

## ✅ 上线检查清单

- [ ] 设置了强随机的 `DJANGO_SECRET_KEY`
- [ ] `DEBUG=False`
- [ ] 配置了正确的 `ALLOWED_HOSTS`
- [ ] 配置了 DeepSeek API Key
- [ ] 创建了管理员账户
- [ ] 测试了前端页面访问
- [ ] 测试了 AI 推荐功能
- [ ] 配置了 HTTPS（生产环境）
- [ ] 设置了数据库备份

---

## 🆘 常见问题

### 1. 静态文件 404

```bash
python manage.py collectstatic --noinput
```

### 2. CSRF 验证失败

检查 `ALLOWED_HOSTS` 和 `CSRF_TRUSTED_ORIGINS` 配置。

### 3. AI 推荐不工作

检查 `LLM_API_KEY` 是否正确配置。

### 4. 数据库迁移失败

```bash
python manage.py migrate --fake-initial
```

### 5. 权限问题

```bash
chmod -R 755 staticfiles media logs
```

---

## 📞 技术支持

如有问题，请提交 Issue 或联系开发团队。
