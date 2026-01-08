"""
AI Agent URL 配置
"""

from django.urls import path
from . import views

urlpatterns = [
    path('quick-recommend/', views.QuickRecommendView.as_view(), name='ai-quick-recommend'),
    path('chat/', views.VIPChatView.as_view(), name='ai-chat'),
    path('quota/', views.AIQuotaView.as_view(), name='ai-quota'),
]
