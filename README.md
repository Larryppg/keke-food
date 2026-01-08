# 科科今天吃什么 🍜

> 华中大首选的AI驱动校园美食决策平台

## 项目简介

解决华中科技大学师生"每天不知道吃什么"的痛点，提供：
- 📋 食堂/餐厅百科（含后厨照片）
- ⭐ 独特的"夯/NPC/拉"锐评体系
- 🤖 AI 智能推荐
- 🚗 外卖红黑榜

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
.\venv\Scripts\activate

# 激活虚拟环境 (Mac/Linux)
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库初始化

```bash
# 生成迁移文件
python manage.py makemigrations

# 执行迁移
python manage.py migrate

# 创建管理员账号
python manage.py createsuperuser
```

### 3. 启动服务

```bash
python manage.py runserver
```

访问:
- 前台: http://127.0.0.1:8000/
- 管理后台: http://127.0.0.1:8000/admin/
- API: http://127.0.0.1:8000/api/

## 项目结构

```
科科今天吃什么/
├── manage.py              # Django 入口
├── keke_food/             # 项目配置
│   ├── settings.py        # 配置文件
│   ├── urls.py            # 路由配置
│   └── wsgi.py
├── core/                  # 核心业务
│   ├── models.py          # 餐厅、菜品、评价模型
│   ├── admin.py           # 管理后台配置
│   ├── views.py           # API 视图
│   ├── serializers.py     # DRF 序列化器
│   └── urls.py
├── users/                 # 用户模块
│   ├── models.py          # 用户画像、VIP
│   └── admin.py
├── ai_agent/              # AI 推荐服务
│   ├── service.py         # 推荐逻辑
│   └── views.py           # AI API
├── templates/             # HTML 模板 (待开发)
├── static/                # 静态资源 (待开发)
├── PRD.md                 # 产品需求文档
├── PROJECT_PROPOSAL.md    # 项目策划书
├── TODO.md                # 开发进度追踪
└── requirements.txt       # 依赖清单
```

## API 文档

### 餐厅相关
| 方法 | 路径 | 描述 |
| :--- | :--- | :--- |
| GET | `/api/restaurants/` | 获取餐厅列表 |
| GET | `/api/restaurants/{id}/` | 获取餐厅详情 |
| GET | `/api/restaurants/{id}/reviews/` | 获取餐厅评价 |
| POST | `/api/restaurants/{id}/favorite/` | 收藏/取消收藏 |

### AI 推荐
| 方法 | 路径 | 描述 |
| :--- | :--- | :--- |
| POST | `/api/ai/quick-recommend/` | 一键推荐 (普通用户, 5次/天) |
| POST | `/api/ai/chat/` | AI 对话 (VIP专属) |
| GET | `/api/ai/quota/` | 查询剩余次数 |

## 技术栈

- **后端**: Python Django + Django REST Framework
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **AI**: DeepSeek / OpenAI 兼容 API

## 团队

华中科技大学学生团队

## License

MIT
