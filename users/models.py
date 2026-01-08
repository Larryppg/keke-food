
"""
用户画像模型

根据 PRD v1.2 数据字典实现，支持会员体系和AI个性化推荐
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserProfile(models.Model):
    """用户扩展信息/画像"""
    
    # 认证等级选项
    CERTIFICATION_CHOICES = [
        (0, '无认证'),
        (1, '⭐ 认证用户'),
        (2, '⭐⭐ 中级认证'),
        (3, '⭐⭐⭐ 高级认证'),
    ]
    
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='profile',
        verbose_name="用户"
    )
    
    # 身份认证
    student_id = models.CharField("学号", max_length=20, blank=True)
    wechat_openid = models.CharField("微信OpenID", max_length=100, blank=True, unique=True, null=True)
    
    # 口味偏好 (VIP专属功能)
    preference_tags = models.JSONField(
        "口味偏好", 
        default=list, 
        blank=True, 
        help_text='如: ["辣", "面食"]'
    )
    avoid_tags = models.JSONField(
        "忌口标签", 
        default=list, 
        blank=True, 
        help_text='如: ["香菜", "折耳根"]'
    )
    
    # 会员体系
    is_vip = models.BooleanField("VIP会员", default=False)
    vip_expire_at = models.DateTimeField("VIP到期时间", null=True, blank=True)
    is_certified_reviewer = models.BooleanField("认证美食评论家", default=False)
    
    # 评价激励体系 (新增)
    approved_review_count = models.IntegerField("已通过评价数", default=0, help_text="审核通过的评价总数")
    certification_level = models.IntegerField(
        "认证等级", 
        choices=CERTIFICATION_CHOICES, 
        default=0,
        help_text="0=无, 1=认证用户(5条), 2=中级认证(20条), 3=高级认证(50条)"
    )
    bonus_ai_quota = models.IntegerField("奖励AI配额", default=0, help_text="评价奖励的不限时AI推荐次数")
    
    # AI 使用配额
    daily_ai_count = models.IntegerField("今日AI使用次数", default=0)
    daily_ai_reset_at = models.DateField("AI次数重置日期", default=timezone.now)
    
    # 积分系统
    points = models.IntegerField("积分", default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        vip_tag = " [VIP]" if self.is_vip else ""
        cert_tag = f" [{self.get_certification_level_display()}]" if self.certification_level > 0 else ""
        return f"{self.user.username}{vip_tag}{cert_tag}"
    
    @property
    def is_vip_active(self):
        """检查VIP是否在有效期内"""
        if not self.is_vip:
            return False
        if self.vip_expire_at is None:
            return False
        return self.vip_expire_at > timezone.now()
    
    @property
    def certification_display(self):
        """返回认证等级显示文本"""
        if self.certification_level == 3:
            return "⭐⭐⭐ 高级认证"
        elif self.certification_level == 2:
            return "⭐⭐ 中级认证"
        elif self.certification_level == 1:
            return "⭐ 认证用户"
        return None
    
    @property
    def certification_badge_class(self):
        """返回认证徽章的CSS类名"""
        if self.certification_level == 3:
            return "bg-gradient-to-r from-yellow-400 to-orange-500 text-white"
        elif self.certification_level == 2:
            return "bg-gradient-to-r from-purple-400 to-pink-500 text-white"
        elif self.certification_level == 1:
            return "bg-gradient-to-r from-blue-400 to-cyan-500 text-white"
        return ""
    
    @property
    def ai_quota_remaining(self):
        """获取剩余AI次数（每日配额 + 奖励配额）"""
        self._reset_daily_quota_if_needed()
        if self.is_vip_active:
            return -1  # -1 表示无限制
        daily_remaining = max(0, 5 - self.daily_ai_count)
        return daily_remaining + self.bonus_ai_quota
    
    @property
    def daily_quota_remaining(self):
        """获取今日剩余每日配额"""
        self._reset_daily_quota_if_needed()
        if self.is_vip_active:
            return -1
        return max(0, 5 - self.daily_ai_count)
    
    def consume_ai_quota(self):
        """消耗一次AI配额，返回是否成功
        优先消耗每日配额，用完再消耗奖励配额
        """
        self._reset_daily_quota_if_needed()
        
        if self.is_vip_active:
            return True  # VIP 无限制
        
        # 优先使用每日配额
        if self.daily_ai_count < 5:
            self.daily_ai_count += 1
            self.save(update_fields=['daily_ai_count'])
            return True
        
        # 每日配额用完，使用奖励配额
        if self.bonus_ai_quota > 0:
            self.bonus_ai_quota -= 1
            self.save(update_fields=['bonus_ai_quota'])
            return True
        
        return False  # 所有配额用完
    
    def _reset_daily_quota_if_needed(self):
        """如果日期变了，重置每日配额"""
        today = timezone.now().date()
        if self.daily_ai_reset_at != today:
            self.daily_ai_count = 0
            self.daily_ai_reset_at = today
            self.save(update_fields=['daily_ai_count', 'daily_ai_reset_at'])
    
    def on_review_approved(self):
        """
        评价审核通过后的奖励处理
        - 普通用户：+5次不限时AI配额
        - VIP用户：更新认证等级
        返回: dict 包含奖励信息
        """
        self.approved_review_count += 1
        reward_info = {
            'review_count': self.approved_review_count,
            'bonus_quota_added': 0,
            'level_up': False,
            'new_level': self.certification_level,
        }
        
        # 普通用户奖励: +5次AI配额
        if not self.is_vip_active:
            self.bonus_ai_quota += 5
            reward_info['bonus_quota_added'] = 5
        
        # VIP用户: 检查认证等级升级
        if self.is_vip_active:
            old_level = self.certification_level
            if self.approved_review_count >= 50 and self.certification_level < 3:
                self.certification_level = 3
            elif self.approved_review_count >= 20 and self.certification_level < 2:
                self.certification_level = 2
            elif self.approved_review_count >= 5 and self.certification_level < 1:
                self.certification_level = 1
            
            if self.certification_level > old_level:
                reward_info['level_up'] = True
                reward_info['new_level'] = self.certification_level
                # 升级时同步更新 is_certified_reviewer
                self.is_certified_reviewer = True
        
        self.save()
        return reward_info
    
    class Meta:
        verbose_name = "用户画像"
        verbose_name_plural = "用户管理"


class DiningHistory(models.Model):
    """用餐历史记录 (用于AI避重推荐)"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dining_history')
    restaurant = models.ForeignKey(
        'core.Restaurant', 
        on_delete=models.CASCADE,
        verbose_name="餐厅"
    )
    visited_at = models.DateTimeField("用餐时间", default=timezone.now)
    
    class Meta:
        verbose_name = "用餐记录"
        verbose_name_plural = "用餐历史"
        ordering = ['-visited_at']
