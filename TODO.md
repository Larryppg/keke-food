# 科科今天吃什么 - 开发进度追踪

> 此文件供 AI 和开发者实时追踪项目进度，遇到问题或变更时会即时更新。
> 最后更新: 2026-01-08 (第一轮开发完成)

---

## 当前阶段: Phase 1 - MVP 核心架构

### 已完成 (Completed) ✅

- [x] **[TASK-001]** Django 项目初始化
  - 完成时间: 2026-01-08
  - 产出: `manage.py`, `keke_food/settings.py`, `requirements.txt`

- [x] **[TASK-002]** 数据库模型实现
  - 完成时间: 2026-01-08
  - 产出: `core/models.py`, `users/models.py`
  - 实现内容:
    - Restaurant (餐厅) - 含官方评级、锐评
    - Dish (菜品)
    - Review (用户评价) - 含审核状态
    - Tag (标签)
    - Favorite (收藏)
    - UserProfile (用户画像) - 含VIP状态、AI配额
    - DiningHistory (用餐历史)

- [x] **[TASK-003]** Django Admin 后台配置
  - 完成时间: 2026-01-08
  - 产出: `core/admin.py`, `users/admin.py`
  - 功能:
    - 餐厅管理 (含评级徽章展示)
    - 菜品内联编辑
    - 评价审核 (批量通过/驳回/精选)
    - 用户VIP状态管理

- [x] **[TASK-004]** API 接口开发 (DRF)
  - 完成时间: 2026-01-08
  - 产出: `core/views.py`, `core/serializers.py`, `core/urls.py`
  - 接口:
    - GET /api/restaurants/ - 餐厅列表 (支持筛选)
    - GET /api/restaurants/{id}/ - 餐厅详情
    - POST /api/restaurants/{id}/favorite/ - 收藏
    - GET /api/restaurants/{id}/reviews/ - 评价列表
    - POST /api/reviews/ - 提交评价
    - GET /api/tags/ - 标签列表
    - GET /api/favorites/ - 我的收藏

- [x] **[TASK-005]** AI 推荐服务
  - 完成时间: 2026-01-08
  - 产出: `ai_agent/service.py`, `ai_agent/views.py`, `ai_agent/urls.py`
  - 功能:
    - 一键推荐 (普通用户, 5次/天限制)
    - VIP对话推荐 (个性化、无限制)
    - 配额查询接口

- [x] **[DOC-001]** 项目策划书 (PROJECT_PROPOSAL.md)
  - 完成时间: 2026-01-08

- [x] **[DOC-002]** 产品需求文档 (PRD.md)
  - 完成时间: 2026-01-08
  - 版本: v1.2

- [x] **[DOC-003]** README 文档
  - 完成时间: 2026-01-08

### 已完成 (Recently Completed) ✅

- [x] **[TASK-006]** 数据库迁移与初始化
  - 完成时间: 2026-01-08
  - 服务器已成功启动: http://127.0.0.1:8000/

### 进行中 (In Progress) 🔄

- [ ] **[TASK-010]** 初始数据录入
  - 状态: 🔄 进行中
  - 描述: 在管理后台录入华科食堂/餐厅的基础数据
  - 入口: http://127.0.0.1:8000/admin/

### 模型更新记录 (2026-01-08)
- ✅ Restaurant 新增: `kitchen_images`, `kitchen_rating`, `kitchen_comment` (后厨状况)
- ✅ Dish 新增: `is_certified` (官方认证菜品)
- ✅ 新增 DishReview 模型 (菜品评价)
- ✅ Admin 后台更新: 后厨评分徽章、菜品认证标识、菜品评价审核
- ✅ Dish 新增: `rating_level` (官方评级), `official_comment` (官方点评), `is_signature` (招牌菜)
- ✅ Dish Admin 完善: 官方评级徽章、用户平均评分显示、评价数链接

### 前端开发记录 (2026-01-08)
- ✅ 基础模板 `base.html` - 底部导航栏、Tailwind CSS 配置
- ✅ 首页 `home.html` - 搜索框、Banner、功能入口、推荐流
- ✅ 餐厅详情页 `restaurant_detail.html` - 图片、锐评、后厨状况、菜品、评价
- ✅ AI 对话页 `ai_chat.html` - 普通用户一键推荐 / VIP 对话界面
- ✅ 发现页 `discover.html` - 筛选标签、餐厅列表
- ✅ 外卖红黑榜 `delivery.html` - 可进校/需出校分类
- ✅ 个人中心 `profile.html` - 用户信息、功能菜单
- ✅ 登录/注册页 `login.html`, `register.html`
- ✅ 前端路由配置完成

### 前端交互完善 (2026-01-08)
- ✅ 搜索功能 `search.html` - 搜索餐厅和菜品、热门搜索
- ✅ 收藏功能 - AJAX 交互、状态切换
- ✅ 写评价 `write_review.html` - 星级评分、内容输入、提交审核
- ✅ 我的收藏 `my_favorites.html`
- ✅ 我的评价 `my_reviews.html` - 显示审核状态

### 部署准备 (2026-01-08)
- ✅ 生产环境配置 `settings_prod.py`
- ✅ 静态文件服务 (WhiteNoise)
- ✅ 部署文档 `DEPLOY.md`
- ✅ 依赖更新 (gunicorn, whitenoise)

### 待完成 (Pending) ⏳

- [ ] **[TASK-007]** 前端页面开发 - 首页
  - 状态: ⏳ 待开始
  - 描述: 实现移动端优先的首页，包含搜索、Banner、推荐流
  - 依赖: TASK-006
  - 相关文件: `templates/index.html`

- [ ] **[TASK-008]** 前端页面开发 - 餐厅详情页
  - 状态: ⏳ 待开始
  - 描述: 展示餐厅信息、官方锐评、菜品、评价
  - 依赖: TASK-006

- [ ] **[TASK-009]** 前端页面开发 - AI对话页
  - 状态: ⏳ 待开始
  - 描述: 普通用户一键推荐 + VIP对话界面
  - 依赖: TASK-006

- [ ] **[TASK-010]** 初始数据录入
  - 状态: ⏳ 待开始
  - 描述: 录入华科食堂/餐厅的基础数据，至少10家
  - 依赖: TASK-006

- [ ] **[TASK-011]** 用户认证系统完善
  - 状态: ⏳ 待开始
  - 描述: 实现登录/注册页面，预留微信登录接口
  - 依赖: TASK-006

---

## 问题追踪 (Issues)

### 已知问题
| ID | 描述 | 状态 | 解决方案 |
| :--- | :--- | :--- | :--- |
| ISS-001 | PowerShell 环境执行命令报错 | 🟡 绕过 | 直接通过文件写入创建项目结构，用户需手动执行命令 |
| ISS-002 | requirements.txt 中文注释导致 GBK 编码错误 | ✅ 已修复 | 移除所有中文注释，仅保留纯 ASCII 内容 |

### 待用户操作
1. 在外部终端执行以下命令：
   ```bash
   # 进入项目目录
   cd "C:\Users\Larryppg\Desktop\Py大作业\科科今天吃什么"
   
   # 创建虚拟环境
   python -m venv venv
   
   # 激活虚拟环境
   .\venv\Scripts\activate
   
   # 安装依赖
   pip install -r requirements.txt
   
   # 数据库迁移
   python manage.py makemigrations
   python manage.py migrate
   
   # 创建管理员
   python manage.py createsuperuser
   
   # 启动服务
   python manage.py runserver
   ```

---

## 技术决策记录 (ADR)

### ADR-001: 项目初始化方式
- **决策**: 由于终端环境问题，采用手动创建文件结构的方式初始化 Django 项目
- **影响**: 用户需在外部终端手动执行依赖安装和迁移命令
- **日期**: 2026-01-08

### ADR-002: AI 服务降级策略
- **决策**: 当 LLM API 不可用时，AI服务自动降级为本地模板推荐
- **原因**: 保证服务可用性，降低对外部API的依赖
- **日期**: 2026-01-08

---

## 变更日志 (Changelog)

### 2026-01-08
- ✅ 创建 TODO.md 文件
- ✅ 完成 TASK-001 Django 项目初始化
- ✅ 完成 TASK-002 数据库模型实现
- ✅ 完成 TASK-003 Django Admin 后台配置
- ✅ 完成 TASK-004 API 接口开发
- ✅ 完成 TASK-005 AI 推荐服务
- ✅ 创建 README.md 使用文档

---

## 服务器上线后待办 (Post-Deployment) 🚀

> 以下任务需要在服务器正式上线后配置和实现

### [TASK-POST-001] AI 服务接入 DeepSeek V3 API
- 状态: ⏳ 服务器上线后实施
- 描述: 将 AI 推荐服务接入 DeepSeek V3 的 API
- 配置项:
  - API Key 配置
  - API Endpoint 设置
  - 请求/响应格式适配
  - 错误处理与降级策略

### [TASK-POST-002] AI 对话式评价功能
- 状态: ⏳ 服务器上线后实施
- 描述: 在保持传统评价体系（星级+文字）的基础上，新增一个通过 AI 对话来发布评价的入口
- 功能设计:
  - 用户可以与 AI 对话描述用餐体验
  - AI 协助用户整理、润色评价内容
  - 用户确认后提交评价
- **AI 行为约束 (重要)**:
  - ❌ **禁止** 帮助用户凭空生成虚假评价内容
  - ✅ **允许** 帮助用户整理、润色、发布真实的用餐评价
  - ❌ **禁止** 删除用户已发布的评论
  - ✅ **允许** 协助用户修改待发布的评价草稿
- 技术实现:
  - 在 System Prompt 中设定 AI 行为边界
  - 评价内容需经用户最终确认
  - 审核流程保持不变

### [TASK-POST-003] 评价激励体系
- 状态: ⏳ 服务器上线后实施
- 描述: 鼓励用户发布真实有效的评价，建立评价奖励机制

#### 普通用户奖励
| 条件 | 奖励 |
| :--- | :--- |
| 发布1条真实有效评价（审核通过） | 获得 **5次不限时** AI推荐机会 |

#### VIP用户奖励与认证体系
| 条件 | 奖励/升级 |
| :--- | :--- |
| 每发布1条真实有效评价 | 收到 **AI定制感谢文段** |
| 累计发布5条真实评价 | 升级为 ⭐ **认证用户** |
| 累计发布20条真实评价 | 升级为 ⭐⭐ **中级认证用户** |
| 累计发布50条真实评价 | 升级为 ⭐⭐⭐ **高级认证用户** |

#### 认证用户特权
- 评论区显示认证标识徽章（⭐/⭐⭐/⭐⭐⭐）
- 评论优先展示
- 专属认证用户头像框/边框

#### 技术实现要点
- UserProfile 模型新增字段:
  - `approved_review_count` - 已通过审核的评价数
  - `certification_level` - 认证等级 (0/1/2/3)
  - `bonus_ai_quota` - 奖励的AI推荐次数（不限时）
- 评价审核通过时触发奖励发放
- VIP感谢文段调用 DeepSeek API 生成

---

## 下一步计划

1. **用户操作**: 按照上述命令初始化环境、执行迁移、启动服务
2. **验证后端**: 访问 `/admin/` 测试管理后台
3. **录入数据**: 在后台录入测试餐厅数据
4. **开发前端**: 开始 HTML 模板开发
