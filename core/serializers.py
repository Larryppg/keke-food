"""
DRF 序列化器

定义 API 响应的数据结构
"""

from rest_framework import serializers
from .models import Tag, Restaurant, Dish, Review, Favorite


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'category']


class DishSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = ['id', 'name', 'price', 'image', 'description', 'is_recommended']


class RestaurantListSerializer(serializers.ModelSerializer):
    """餐厅列表序列化器（简化版）"""
    rating_level_display = serializers.CharField(source='rating_display', read_only=True)
    tags = serializers.SlugRelatedField(many=True, read_only=True, slug_field='name')
    
    class Meta:
        model = Restaurant
        fields = [
            'id', 'name', 'location', 'category', 'average_price',
            'rating_level', 'rating_level_display', 'cover_image',
            'is_canteen', 'is_takeout', 'takeout_can_enter', 'tags'
        ]


class RestaurantDetailSerializer(serializers.ModelSerializer):
    """餐厅详情序列化器（完整版）"""
    rating_level_display = serializers.CharField(source='rating_display', read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    dishes = DishSerializer(many=True, read_only=True)
    review_count = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()
    
    class Meta:
        model = Restaurant
        fields = [
            'id', 'name', 'location', 'category', 'phone', 'opening_hours', 'average_price',
            'rating_level', 'rating_level_display', 'official_review',
            'is_canteen', 'is_takeout', 'takeout_can_enter', 'delivery_time',
            'cover_image', 'kitchen_image', 'environment_images',
            'tags', 'dishes', 'is_verified',
            'review_count', 'is_favorited'
        ]
    
    def get_review_count(self, obj):
        return obj.reviews.filter(status='approved').count()
    
    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(user=request.user, restaurant=obj).exists()
        return False


class ReviewSerializer(serializers.ModelSerializer):
    """评价序列化器"""
    username = serializers.CharField(source='user.username', read_only=True)
    is_certified = serializers.BooleanField(source='is_certified_review', read_only=True)
    
    class Meta:
        model = Review
        fields = ['id', 'username', 'rating', 'content', 'images', 'is_certified', 'created_at']


class ReviewCreateSerializer(serializers.ModelSerializer):
    """创建评价的序列化器"""
    class Meta:
        model = Review
        fields = ['restaurant', 'rating', 'content', 'images']
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        # 检查是否为认证评论家
        if hasattr(validated_data['user'], 'profile'):
            validated_data['is_certified_review'] = validated_data['user'].profile.is_certified_reviewer
        return super().create(validated_data)


class AIQuickRecommendSerializer(serializers.Serializer):
    """一键推荐响应"""
    time_period = serializers.CharField()
    reply = serializers.CharField()
    recommendation = RestaurantListSerializer()
    quota = serializers.DictField()


class AIChatRequestSerializer(serializers.Serializer):
    """VIP对话请求"""
    message = serializers.CharField(max_length=500)
    session_id = serializers.CharField(required=False, allow_blank=True)


class AIChatResponseSerializer(serializers.Serializer):
    """VIP对话响应"""
    reply = serializers.CharField()
    recommendation = RestaurantListSerializer(allow_null=True)
    context_used = serializers.BooleanField()
