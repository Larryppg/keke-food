"""
API 视图

实现餐厅、评价等 RESTful 接口
"""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q

from .models import Restaurant, Dish, Review, Favorite, Tag
from .serializers import (
    RestaurantListSerializer, RestaurantDetailSerializer,
    DishSerializer, ReviewSerializer, ReviewCreateSerializer,
    TagSerializer
)


class IsAuthenticatedOrReadOnly(permissions.BasePermission):
    """自定义权限：允许读取，写操作需登录"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated


class RestaurantViewSet(viewsets.ReadOnlyModelViewSet):
    """
    餐厅 API
    
    list: 获取餐厅列表 (支持筛选)
    retrieve: 获取餐厅详情
    """
    queryset = Restaurant.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return RestaurantDetailSerializer
        return RestaurantListSerializer
    
    def get_queryset(self):
        queryset = Restaurant.objects.all()
        
        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(location__icontains=search)
            )
        
        # 分类筛选
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        
        # 评级筛选
        rating = self.request.query_params.get('rating')
        if rating:
            queryset = queryset.filter(rating_level=rating)
        
        # 是否食堂
        is_canteen = self.request.query_params.get('is_canteen')
        if is_canteen is not None:
            queryset = queryset.filter(is_canteen=is_canteen.lower() == 'true')
        
        # 是否外卖
        is_takeout = self.request.query_params.get('is_takeout')
        if is_takeout is not None:
            queryset = queryset.filter(is_takeout=is_takeout.lower() == 'true')
        
        # 外卖可进校
        can_enter = self.request.query_params.get('can_enter')
        if can_enter is not None:
            queryset = queryset.filter(takeout_can_enter=can_enter.lower() == 'true')
        
        # 标签筛选
        tag = self.request.query_params.get('tag')
        if tag:
            queryset = queryset.filter(tags__name=tag)
        
        return queryset.distinct()
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def favorite(self, request, pk=None):
        """收藏/取消收藏餐厅"""
        restaurant = self.get_object()
        favorite, created = Favorite.objects.get_or_create(
            user=request.user,
            restaurant=restaurant
        )
        
        if not created:
            # 已收藏，取消收藏
            favorite.delete()
            return Response({'status': 'unfavorited'})
        
        return Response({'status': 'favorited'})
    
    @action(detail=True, methods=['get'])
    def reviews(self, request, pk=None):
        """获取餐厅的评价列表"""
        restaurant = self.get_object()
        reviews = restaurant.reviews.filter(status__in=['approved', 'featured'])
        
        # 排序
        order = request.query_params.get('order', 'newest')
        if order == 'newest':
            reviews = reviews.order_by('-created_at')
        elif order == 'rating':
            reviews = reviews.order_by('-rating', '-created_at')
        
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class ReviewViewSet(viewsets.ModelViewSet):
    """
    评价 API
    
    create: 提交评价 (需登录)
    list: 获取我的评价
    """
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ReviewCreateSerializer
        return ReviewSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        
        return Response({
            'message': '评价已提交，审核通过后将展示',
            'review_id': review.id
        }, status=status.HTTP_201_CREATED)


class TagListView(APIView):
    """获取所有标签"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        tags = Tag.objects.all()
        
        # 按分类分组
        category = request.query_params.get('category')
        if category:
            tags = tags.filter(category=category)
        
        serializer = TagSerializer(tags, many=True)
        return Response(serializer.data)


class FavoriteListView(APIView):
    """获取我的收藏"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        favorites = Favorite.objects.filter(user=request.user).select_related('restaurant')
        restaurants = [f.restaurant for f in favorites]
        serializer = RestaurantListSerializer(restaurants, many=True)
        return Response(serializer.data)
