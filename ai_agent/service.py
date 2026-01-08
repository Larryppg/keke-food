"""
AI 推荐服务核心逻辑

实现普通用户一键推荐 & VIP用户对话推荐
"""

import os
import random
import requests
from datetime import datetime, timedelta
from django.utils import timezone
from django.conf import settings

# 获取 API 配置 (从环境变量读取)
LLM_API_KEY = os.getenv('LLM_API_KEY', '')
LLM_API_URL = os.getenv('LLM_API_URL', 'https://api.deepseek.com/v1/chat/completions')
LLM_MODEL_BASIC = os.getenv('LLM_MODEL_BASIC', 'deepseek-chat')  # 普通用户
LLM_MODEL_ADVANCED = os.getenv('LLM_MODEL_ADVANCED', 'deepseek-chat')  # VIP用户


def get_time_period():
    """根据当前时间返回时段"""
    hour = datetime.now().hour
    if 6 <= hour < 9:
        return '早餐'
    elif 11 <= hour < 14:
        return '午餐'
    elif 14 <= hour < 17:
        return '下午茶'
    elif 17 <= hour < 20:
        return '晚餐'
    elif 20 <= hour < 24 or hour < 2:
        return '夜宵'
    else:
        return '深夜'


def get_quick_recommendation(user=None, exclude_ids=None):
    """
    一键推荐 (普通用户)
    
    根据当前时段 + 评分较高的餐厅随机推荐
    """
    from core.models import Restaurant
    
    time_period = get_time_period()
    exclude_ids = exclude_ids or []
    
    # 查询评分 >= 3 (夯及以上) 的餐厅
    queryset = Restaurant.objects.filter(rating_level__gte=3)
    
    if exclude_ids:
        queryset = queryset.exclude(id__in=exclude_ids)
    
    # 获取候选列表
    candidates = list(queryset[:20])  # 最多取20个
    
    if not candidates:
        return None, "暂时没有合适的推荐，试试去发现页逛逛？"
    
    # 随机选一个
    restaurant = random.choice(candidates)
    
    # 生成推荐语 (简化版，不调用大模型)
    reply = _generate_quick_reply(restaurant, time_period)
    
    return restaurant, reply


def _generate_quick_reply(restaurant, time_period):
    """生成快速推荐语（本地模板，降低成本）"""
    templates = [
        f"{time_period}就吃这个！{restaurant.name}，{restaurant.rating_display}级推荐~",
        f"给你推荐 {restaurant.name}，评级「{restaurant.rating_display}」，去试试吧！",
        f"{restaurant.name} 怎么样？{restaurant.rating_display}级，{time_period}吃正合适~",
        f"科科推荐：{restaurant.name}！位于{restaurant.location}，{restaurant.rating_display}评级！",
    ]
    return random.choice(templates)


def get_vip_recommendation(user, message, session_history=None):
    """
    VIP 对话推荐
    
    基于用户画像 + 历史记录 + 大模型生成个性化推荐
    """
    from core.models import Restaurant
    from users.models import DiningHistory
    
    # 获取用户画像
    profile = user.profile
    preference_tags = profile.preference_tags or []
    avoid_tags = profile.avoid_tags or []
    
    # 获取用户近7天去过的餐厅
    seven_days_ago = timezone.now() - timedelta(days=7)
    recent_visits = DiningHistory.objects.filter(
        user=user,
        visited_at__gte=seven_days_ago
    ).values_list('restaurant_id', flat=True)
    recent_visit_ids = list(recent_visits)
    
    # 构建候选餐厅列表
    queryset = Restaurant.objects.filter(rating_level__gte=2)
    
    # 排除近期去过的
    if recent_visit_ids:
        queryset = queryset.exclude(id__in=recent_visit_ids)
    
    # 优先匹配用户偏好标签
    if preference_tags:
        queryset = queryset.filter(tags__name__in=preference_tags).distinct()
    
    candidates = list(queryset[:10])
    
    if not candidates:
        # 如果没有匹配的，放宽条件
        candidates = list(Restaurant.objects.filter(rating_level__gte=3)[:10])
    
    if not candidates:
        return None, "抱歉，暂时没有找到合适的推荐。换个需求试试？"
    
    # 调用大模型生成回复
    reply, recommended = _call_llm_for_recommendation(
        user_message=message,
        candidates=candidates,
        preference_tags=preference_tags,
        avoid_tags=avoid_tags,
        recent_visits=recent_visit_ids
    )
    
    return recommended, reply


def _call_llm_for_recommendation(user_message, candidates, preference_tags, avoid_tags, recent_visits):
    """
    调用大模型生成推荐
    
    如果 API 不可用，回退到本地模板
    """
    if not LLM_API_KEY:
        # 没有配置 API Key，使用本地模板
        restaurant = random.choice(candidates)
        reply = f"根据你的需求，推荐 {restaurant.name}（{restaurant.rating_display}），位于 {restaurant.location}。"
        return reply, restaurant
    
    # 构建 Prompt
    candidates_text = "\n".join([
        f"- {r.name} ({r.rating_display}) - {r.location} - 人均¥{r.average_price or '未知'}"
        for r in candidates[:5]
    ])
    
    prompt = f"""你是"科科"，华中科技大学的美食推荐助手，性格活泼幽默。

用户画像：
- 口味偏好：{', '.join(preference_tags) if preference_tags else '暂无'}
- 忌口：{', '.join(avoid_tags) if avoid_tags else '暂无'}

用户需求：{user_message}

候选餐厅（已根据用户偏好筛选）：
{candidates_text}

请从候选中推荐1家最合适的餐厅，用轻松幽默的语气回复。
要求：
1. 回复控制在50字以内
2. 如果用户有口味偏好，可以提一下
3. 在回复最后用 [推荐:餐厅名] 标注你推荐的餐厅
"""

    try:
        response = requests.post(
            LLM_API_URL,
            headers={
                'Authorization': f'Bearer {LLM_API_KEY}',
                'Content-Type': 'application/json'
            },
            json={
                'model': LLM_MODEL_ADVANCED,
                'messages': [{'role': 'user', 'content': prompt}],
                'max_tokens': 200,
                'temperature': 0.8
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            reply = result['choices'][0]['message']['content']
            
            # 解析推荐的餐厅
            recommended = candidates[0]  # 默认第一个
            for r in candidates:
                if r.name in reply:
                    recommended = r
                    break
            
            # 清理回复中的标注
            reply = reply.replace(f'[推荐:{recommended.name}]', '').strip()
            
            return reply, recommended
        else:
            raise Exception(f"API Error: {response.status_code}")
            
    except Exception as e:
        # API 失败，回退到本地模板
        restaurant = random.choice(candidates)
        reply = f"推荐你去 {restaurant.name}，{restaurant.rating_display}评级，位于{restaurant.location}！"
        return reply, restaurant
