"""
Django Admin 后台配置

为运营团队提供高效的内容管理界面
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Tag, Restaurant, Dish, Review, Favorite, DishReview


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'restaurant_count']
    list_filter = ['category']
    search_fields = ['name']
    
    def restaurant_count(self, obj):
        return obj.restaurants.count()
    restaurant_count.short_description = '关联餐厅数'


class DishInline(admin.TabularInline):
    """菜品内联编辑"""
    model = Dish
    extra = 1
    fields = ['name', 'price', 'rating_level', 'is_signature', 'is_certified', 'image']


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'rating_badge', 'kitchen_rating_badge', 'is_canteen', 'is_takeout', 'weight', 'is_verified', 'updated_at']
    list_filter = ['rating_level', 'kitchen_rating', 'is_canteen', 'is_takeout', 'is_verified', 'category']
    search_fields = ['name', 'location']
    list_editable = ['weight', 'is_verified']
    filter_horizontal = ['tags']
    inlines = [DishInline]
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'location', 'category', 'phone', 'opening_hours', 'average_price')
        }),
        ('官方锐评 ⭐', {
            'fields': ('rating_level', 'official_review'),
            'description': '请谨慎填写，这是平台的核心价值！'
        }),
        ('后厨状况 🍳', {
            'fields': ('kitchen_image', 'kitchen_images', 'kitchen_rating', 'kitchen_comment'),
            'description': '后厨卫生是食品安全的关键！'
        }),
        ('类型标识', {
            'fields': ('is_canteen', 'is_takeout', 'takeout_can_enter', 'delivery_time')
        }),
        ('图片资源', {
            'fields': ('cover_image', 'environment_images'),
            'classes': ('collapse',)
        }),
        ('标签', {
            'fields': ('tags',)
        }),
        ('商业化', {
            'fields': ('weight', 'is_verified'),
            'classes': ('collapse',)
        }),
    )
    
    def rating_badge(self, obj):
        """评级徽章显示"""
        colors = {5: '#FFD700', 4: '#FF4500', 3: '#1E90FF', 2: '#808080', 1: '#000000', 0: '#CCCCCC'}
        color = colors.get(obj.rating_level, '#CCCCCC')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 4px;">{}</span>',
            color, obj.get_rating_level_display()
        )
    rating_badge.short_description = '评级'
    
    def kitchen_rating_badge(self, obj):
        """后厨评分徽章"""
        if obj.kitchen_rating == 0:
            return format_html('<span style="color: #999;">未评分</span>')
        colors = {5: '#28A745', 4: '#5CB85C', 3: '#F0AD4E', 2: '#D9534F', 1: '#C9302C'}
        color = colors.get(obj.kitchen_rating, '#999')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 4px;">🍳 {}分</span>',
            color, obj.kitchen_rating
        )
    kitchen_rating_badge.short_description = '后厨评分'


class DishReviewInline(admin.TabularInline):
    """菜品评价内联"""
    model = DishReview
    extra = 0
    readonly_fields = ['user', 'rating', 'content', 'created_at']
    fields = ['user', 'rating', 'content', 'status', 'created_at']
    can_delete = False


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ['name', 'restaurant', 'price', 'rating_badge', 'is_signature_badge', 'is_certified_badge', 'is_recommended', 'user_rating', 'review_count']
    list_filter = ['rating_level', 'is_signature', 'is_certified', 'is_recommended', 'restaurant']
    search_fields = ['name', 'restaurant__name']
    list_editable = ['is_recommended']
    inlines = [DishReviewInline]
    
    fieldsets = (
        ('基本信息', {
            'fields': ('restaurant', 'name', 'price', 'image', 'description')
        }),
        ('官方评分与点评 ⭐', {
            'fields': ('rating_level', 'official_comment'),
            'description': '管理员对该菜品的官方评价'
        }),
        ('标识', {
            'fields': ('is_signature', 'is_certified', 'is_recommended')
        }),
    )
    
    def rating_badge(self, obj):
        """评级徽章"""
        if obj.rating_level == 0:
            return format_html('<span style="color: #999;">未评级</span>')
        colors = {5: '#FFD700', 4: '#FF4500', 3: '#1E90FF', 2: '#808080', 1: '#000000'}
        color = colors.get(obj.rating_level, '#CCCCCC')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 6px; border-radius: 4px;">{}</span>',
            color, obj.rating_display
        )
    rating_badge.short_description = '官方评级'
    
    def is_signature_badge(self, obj):
        if obj.is_signature:
            return format_html('<span style="color: #FF4500;">🌟 招牌</span>')
        return '-'
    is_signature_badge.short_description = '招牌'
    
    def is_certified_badge(self, obj):
        if obj.is_certified:
            return format_html('<span style="color: #28A745;">✓ 认证</span>')
        return '-'
    is_certified_badge.short_description = '认证'
    
    def user_rating(self, obj):
        avg = obj.user_average_rating
        if avg:
            return format_html('<span style="color: #F0AD4E;">⭐ {}</span>', avg)
        return '-'
    user_rating.short_description = '用户评分'
    
    def review_count(self, obj):
        count = obj.dish_reviews.count()
        if count > 0:
            return format_html('<a href="/admin/core/dishreview/?dish__id={}">{} 条</a>', obj.id, count)
        return '0 条'
    review_count.short_description = '评价数'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'restaurant', 'rating', 'status_badge', 'is_certified_review', 'created_at']
    list_filter = ['status', 'rating', 'is_certified_review']
    search_fields = ['user__username', 'restaurant__name', 'content']
    list_editable = []
    actions = ['approve_reviews', 'reject_reviews', 'feature_reviews']
    readonly_fields = ['user', 'restaurant', 'rating', 'content', 'images', 'created_at']
    
    fieldsets = (
        ('评价内容', {
            'fields': ('user', 'restaurant', 'rating', 'content', 'images', 'created_at')
        }),
        ('审核操作', {
            'fields': ('status', 'reject_reason', 'is_certified_review')
        }),
    )
    
    def status_badge(self, obj):
        colors = {
            'pending': '#FFA500',
            'approved': '#28A745',
            'rejected': '#DC3545',
            'featured': '#6F42C1'
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 4px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = '状态'
    
    def save_model(self, request, obj, form, change):
        """重写保存方法，实现审核通过后的奖励发放"""
        old_status = None
        if change and obj.pk:
            try:
                old_obj = Review.objects.get(pk=obj.pk)
                old_status = old_obj.status
            except Review.DoesNotExist:
                pass
        
        super().save_model(request, obj, form, change)
        
        # 如果状态从非通过变为通过（approved 或 featured），发放奖励
        if old_status not in ['approved', 'featured'] and obj.status in ['approved', 'featured']:
            if hasattr(obj.user, 'profile'):
                reward_info = obj.user.profile.on_review_approved()
                # 可以在这里添加消息提示
                if reward_info['bonus_quota_added'] > 0:
                    self.message_user(request, f"已为用户 {obj.user.username} 发放 {reward_info['bonus_quota_added']} 次AI推荐配额奖励！")
                if reward_info['level_up']:
                    level_names = {1: '认证用户', 2: '中级认证', 3: '高级认证'}
                    self.message_user(request, f"🎉 用户 {obj.user.username} 已升级为 {level_names.get(reward_info['new_level'], '')}！")
    
    @admin.action(description='批量通过选中的评价（含奖励发放）')
    def approve_reviews(self, request, queryset):
        approved_count = 0
        for review in queryset.filter(status='pending'):
            review.status = 'approved'
            review.save()
            # 发放奖励
            if hasattr(review.user, 'profile'):
                review.user.profile.on_review_approved()
            approved_count += 1
        self.message_user(request, f"已通过 {approved_count} 条评价并发放奖励！")
    
    @admin.action(description='批量驳回选中的评价')
    def reject_reviews(self, request, queryset):
        queryset.update(status='rejected')
    
    @admin.action(description='设为精选评价（含奖励发放）')
    def feature_reviews(self, request, queryset):
        featured_count = 0
        for review in queryset:
            old_status = review.status
            review.status = 'featured'
            review.save()
            # 如果之前未通过，发放奖励
            if old_status not in ['approved', 'featured']:
                if hasattr(review.user, 'profile'):
                    review.user.profile.on_review_approved()
            featured_count += 1
        self.message_user(request, f"已将 {featured_count} 条评价设为精选！")


@admin.register(DishReview)
class DishReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'dish', 'dish_restaurant', 'rating', 'status_badge', 'created_at']
    list_filter = ['status', 'rating', 'dish__restaurant']
    search_fields = ['user__username', 'dish__name', 'content']
    actions = ['approve_reviews', 'reject_reviews']
    readonly_fields = ['user', 'dish', 'rating', 'content', 'image', 'created_at']
    
    fieldsets = (
        ('评价内容', {
            'fields': ('user', 'dish', 'rating', 'content', 'image', 'created_at')
        }),
        ('审核操作', {
            'fields': ('status',)
        }),
    )
    
    def dish_restaurant(self, obj):
        return obj.dish.restaurant.name
    dish_restaurant.short_description = '所属餐厅'
    
    def status_badge(self, obj):
        colors = {
            'pending': '#FFA500',
            'approved': '#28A745',
            'rejected': '#DC3545',
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 4px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = '状态'
    
    @admin.action(description='批量通过选中的评价')
    def approve_reviews(self, request, queryset):
        queryset.update(status='approved')
    
    @admin.action(description='批量驳回选中的评价')
    def reject_reviews(self, request, queryset):
        queryset.update(status='rejected')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'restaurant', 'created_at']
    list_filter = ['created_at']


# 自定义 Admin 站点标题
admin.site.site_header = '科科今天吃什么 - 管理后台'
admin.site.site_title = 'KeKe Admin'
admin.site.index_title = '欢迎使用后台管理系统'
