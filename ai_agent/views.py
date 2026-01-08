"""
AI 推荐 API 视图
"""

from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response

from .service import get_time_period, get_quick_recommendation, get_vip_recommendation
from core.serializers import RestaurantListSerializer


class QuickRecommendView(APIView):
    """
    一键推荐 API (普通用户)
    
    POST /api/ai/quick-recommend/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        user = request.user
        profile = user.profile
        
        # 检查配额
        if not profile.consume_ai_quota():
            return Response({
                'code': 429,
                'message': '今日推荐次数已用完，明天再来吧~',
                'data': {
                    'upgrade_url': '/vip/intro'
                }
            }, status=status.HTTP_429_TOO_MANY_REQUESTS)
        
        # 获取上次推荐的餐厅ID (用于排除)
        exclude_ids = request.data.get('exclude_ids', [])
        
        # 获取推荐
        restaurant, reply = get_quick_recommendation(user, exclude_ids)
        
        if not restaurant:
            return Response({
                'code': 404,
                'message': reply
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 计算剩余配额
        remaining = profile.ai_quota_remaining
        
        return Response({
            'code': 200,
            'data': {
                'time_period': get_time_period(),
                'reply': reply,
                'recommendation': RestaurantListSerializer(restaurant).data,
                'quota': {
                    'used': 5 - remaining if remaining >= 0 else 0,
                    'total': 5,
                    'remaining': remaining,
                    'is_vip': profile.is_vip_active
                }
            }
        })


class VIPChatView(APIView):
    """
    VIP 对话推荐 API
    
    POST /api/ai/chat/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        user = request.user
        profile = user.profile
        
        # 检查 VIP 状态
        if not profile.is_vip_active:
            return Response({
                'code': 403,
                'message': '此功能仅限VIP会员使用',
                'data': {
                    'upgrade_url': '/vip/intro'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        message = request.data.get('message', '').strip()
        if not message:
            return Response({
                'code': 400,
                'message': '请输入你的需求'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 获取推荐
        restaurant, reply = get_vip_recommendation(user, message)
        
        return Response({
            'code': 200,
            'data': {
                'reply': reply,
                'recommendation': RestaurantListSerializer(restaurant).data if restaurant else None,
                'context_used': True  # VIP 始终使用用户画像
            }
        })


class AIQuotaView(APIView):
    """
    查询 AI 配额
    
    GET /api/ai/quota/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        profile = request.user.profile
        remaining = profile.ai_quota_remaining
        
        return Response({
            'code': 200,
            'data': {
                'is_vip': profile.is_vip_active,
                'remaining': remaining if remaining >= 0 else 'unlimited',
                'total': 5 if not profile.is_vip_active else 'unlimited',
                'used': 5 - remaining if remaining >= 0 else 0
            }
        })
