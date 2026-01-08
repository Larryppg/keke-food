"""
用户管理后台
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import UserProfile, DiningHistory


class UserProfileInline(admin.StackedInline):
    """用户画像内联编辑"""
    model = UserProfile
    can_delete = False
    verbose_name_plural = '用户画像'
    
    fieldsets = (
        ('身份认证', {
            'fields': ('student_id', 'wechat_openid')
        }),
        ('会员状态', {
            'fields': ('is_vip', 'vip_expire_at', 'is_certified_reviewer', 'points')
        }),
        ('评价激励体系', {
            'fields': ('approved_review_count', 'certification_level', 'bonus_ai_quota'),
            'description': '通过审核的评价数自动统计，认证等级根据评价数自动升级'
        }),
        ('AI配额', {
            'fields': ('daily_ai_count', 'daily_ai_reset_at'),
            'classes': ('collapse',)
        }),
        ('口味偏好 (VIP)', {
            'fields': ('preference_tags', 'avoid_tags'),
            'classes': ('collapse',)
        }),
    )


class CustomUserAdmin(BaseUserAdmin):
    """扩展默认的 User Admin"""
    inlines = [UserProfileInline]
    list_display = ['username', 'email', 'student_id_display', 'wechat_status', 'is_vip_badge', 'certification_badge', 'approved_reviews', 'bonus_quota', 'date_joined']
    list_filter = BaseUserAdmin.list_filter + ('profile__is_vip',)
    search_fields = BaseUserAdmin.search_fields + ('profile__student_id',)
    
    def student_id_display(self, obj):
        try:
            if hasattr(obj, 'profile') and obj.profile and obj.profile.student_id:
                student_id = obj.profile.student_id
                # 显示学号类型
                type_map = {'U': '本科', 'M': '硕士', 'D': '博士'}
                type_code = student_id[0].upper() if student_id else ''
                type_name = type_map.get(type_code, '')
                return format_html('<span title="{}">{}</span>', type_name, student_id)
        except Exception:
            pass
        return '-'
    student_id_display.short_description = '学号'
    
    def wechat_status(self, obj):
        try:
            if hasattr(obj, 'profile') and obj.profile and obj.profile.wechat_openid:
                return format_html('<span style="color: #07C160;">✓ 已绑定</span>')
        except Exception:
            pass
        return '-'
    wechat_status.short_description = '微信'
    
    def is_vip_badge(self, obj):
        try:
            if hasattr(obj, 'profile') and obj.profile and obj.profile.is_vip_active:
                return format_html('<span style="color: gold;">💎 VIP</span>')
        except Exception:
            pass
        return '-'
    is_vip_badge.short_description = '会员'
    
    def certification_badge(self, obj):
        try:
            if not hasattr(obj, 'profile') or not obj.profile:
                return '-'
            level = getattr(obj.profile, 'certification_level', 0) or 0
            if level == 3:
                return format_html('<span style="background: linear-gradient(90deg, #FFD700, #FFA500); color: white; padding: 2px 6px; border-radius: 4px;">⭐⭐⭐ 高级认证</span>')
            elif level == 2:
                return format_html('<span style="background: linear-gradient(90deg, #9B59B6, #E91E63); color: white; padding: 2px 6px; border-radius: 4px;">⭐⭐ 中级认证</span>')
            elif level == 1:
                return format_html('<span style="background: linear-gradient(90deg, #3498DB, #00BCD4); color: white; padding: 2px 6px; border-radius: 4px;">⭐ 认证用户</span>')
            elif getattr(obj.profile, 'is_certified_reviewer', False):
                return format_html('<span style="color: #6F42C1;">✓ 认证评论家</span>')
        except Exception:
            pass
        return '-'
    certification_badge.short_description = '认证等级'
    
    def approved_reviews(self, obj):
        try:
            if hasattr(obj, 'profile') and obj.profile:
                count = getattr(obj.profile, 'approved_review_count', 0) or 0
                if count > 0:
                    return format_html('<span style="color: #28A745;">{} 条</span>', count)
        except Exception:
            pass
        return '0'
    approved_reviews.short_description = '通过评价'
    
    def bonus_quota(self, obj):
        try:
            if hasattr(obj, 'profile') and obj.profile:
                quota = getattr(obj.profile, 'bonus_ai_quota', 0) or 0
                if quota > 0:
                    return format_html('<span style="color: #17A2B8;">{} 次</span>', quota)
        except Exception:
            pass
        return '-'
    bonus_quota.short_description = '奖励配额'


# 重新注册 User Admin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(DiningHistory)
class DiningHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'restaurant', 'visited_at']
    list_filter = ['visited_at']
    search_fields = ['user__username', 'restaurant__name']
