"""
科科今天吃什么 - URL 配置
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from core.frontend_views import (
    home, discover, restaurant_detail, ai_chat, 
    delivery, profile, user_login, user_logout, user_register,
    search, write_review, submit_review, toggle_favorite,
    my_favorites, my_reviews, vip_page, dining_history, settings_page,
    weekly_top
)
from users.wechat_auth import wechat_login, wechat_callback, bind_wechat, unbind_wechat

urlpatterns = [
    # 管理后台
    path('admin/', admin.site.urls),
    
    # API 接口
    path('api/', include('core.urls')),
    path('api/ai/', include('ai_agent.urls')),
    
    # 前端页面
    path('', home, name='home'),
    path('discover/', discover, name='discover'),
    path('search/', search, name='search'),
    path('restaurant/<int:pk>/', restaurant_detail, name='restaurant_detail'),
    path('restaurant/<int:pk>/review/', write_review, name='write_review'),
    path('restaurant/<int:pk>/review/submit/', submit_review, name='submit_review'),
    path('restaurant/<int:pk>/favorite/', toggle_favorite, name='toggle_favorite'),
    path('ai/', ai_chat, name='ai_chat'),
    path('delivery/', delivery, name='delivery'),
    path('profile/', profile, name='profile'),
    path('my/favorites/', my_favorites, name='my_favorites'),
    path('my/reviews/', my_reviews, name='my_reviews'),
    path('my/history/', dining_history, name='dining_history'),
    path('vip/', vip_page, name='vip'),
    path('settings/', settings_page, name='settings'),
    path('weekly-top/', weekly_top, name='weekly_top'),
    
    # 用户认证
    path('login/', user_login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('register/', user_register, name='register'),
    
    # 微信登录 (预留接口)
    path('auth/wechat/', wechat_login, name='wechat_login'),
    path('auth/wechat/callback/', wechat_callback, name='wechat_callback'),
    path('auth/wechat/bind/', bind_wechat, name='wechat_bind'),
    path('auth/wechat/unbind/', unbind_wechat, name='wechat_unbind'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
