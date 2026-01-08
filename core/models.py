"""
核心数据模型 - 餐厅、菜品、评价、标签

根据 PRD v1.2 数据字典实现
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Tag(models.Model):
    """标签模型"""
    CATEGORY_CHOICES = [
        ('scene', '场景'),      # 聚餐、约会、一人食
        ('taste', '口味'),      # 辣、甜、清淡
        ('cuisine', '菜系'),    # 川菜、湘菜、粤菜
        ('facility', '设施'),   # 有空调、插座多
        ('feature', '特色'),    # 阿姨手稳、分量大
    ]
    
    name = models.CharField("标签名", max_length=50, unique=True)
    category = models.CharField("分类", max_length=20, choices=CATEGORY_CHOICES)
    
    def __str__(self):
        return f"{self.get_category_display()}: {self.name}"
    
    class Meta:
        verbose_name = "标签"
        verbose_name_plural = "标签管理"


class Restaurant(models.Model):
    """餐厅/商家模型"""
    
    # 官方评级枚举
    RATING_CHOICES = [
        (5, '👑 人上人'),
        (4, '🔥 顶尖'),
        (3, '👍 夯'),
        (2, '😐 NPC'),
        (1, '💣 拉'),
        (0, '❓ 暂无评级'),  # 达不到NPC标准的不予定论
    ]
    
    # 基本信息
    name = models.CharField("餐厅名称", max_length=100)
    location = models.CharField("位置描述", max_length=200, help_text="例如：韵苑食堂一楼左侧")
    category = models.CharField("分类", max_length=50, default="综合", help_text="面食/快餐/火锅等")
    phone = models.CharField("联系电话", max_length=20, blank=True)
    opening_hours = models.CharField("营业时间", max_length=100, blank=True, help_text="例如：07:00-21:00")
    average_price = models.DecimalField("人均消费", max_digits=6, decimal_places=2, null=True, blank=True)
    
    # 核心评级字段
    rating_level = models.IntegerField("官方评级", choices=RATING_CHOICES, default=0)
    official_review = models.TextField("官方锐评", blank=True, help_text="管理员撰写的锐评内容")
    
    # 校内/外卖相关
    is_canteen = models.BooleanField("校内食堂", default=True, help_text="是否为校内食堂")
    is_takeout = models.BooleanField("支持外卖", default=False)
    takeout_can_enter = models.BooleanField("外卖可进校", default=False, help_text="外卖是否可以送到校内")
    delivery_time = models.CharField("平均送达时间", max_length=50, blank=True, help_text="例如：约40分钟")
    
    # 图片资源
    cover_image = models.ImageField("封面图", upload_to='restaurants/covers/', blank=True)
    environment_images = models.JSONField("环境照片", default=list, blank=True, help_text="多张环境照URL列表")
    
    # 后厨状况 (特色功能)
    kitchen_image = models.ImageField("后厨照片", upload_to='restaurants/kitchens/', blank=True)
    kitchen_images = models.JSONField("后厨照片集", default=list, blank=True, help_text="多张后厨照URL列表")
    kitchen_rating = models.IntegerField(
        "后厨评分", 
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        help_text="0-5分，0表示未评分"
    )
    kitchen_comment = models.TextField("后厨评价", blank=True, help_text="对后厨卫生状况的评价")
    
    # 标签
    tags = models.ManyToManyField(Tag, blank=True, related_name='restaurants', verbose_name="标签")
    
    # 商业化字段
    weight = models.IntegerField("排序权重", default=0, help_text="越高越靠前，用于置顶/竞价")
    is_verified = models.BooleanField("商家认证", default=False, help_text="是否为官方认证商家")
    
    # 时间戳
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.get_rating_level_display()})"
    
    @property
    def rating_display(self):
        """返回评级的显示文本（不含emoji）"""
        mapping = {5: '人上人', 4: '顶尖', 3: '夯', 2: 'NPC', 1: '拉', 0: '暂无评级'}
        return mapping.get(self.rating_level, '暂无评级')
    
    class Meta:
        verbose_name = "餐厅/商家"
        verbose_name_plural = "餐厅管理"
        ordering = ['-weight', '-rating_level', '-updated_at']


class Dish(models.Model):
    """菜品模型"""
    
    # 菜品评级枚举 (与餐厅一致)
    RATING_CHOICES = [
        (5, '👑 人上人'),
        (4, '🔥 顶尖'),
        (3, '👍 夯'),
        (2, '😐 NPC'),
        (1, '💣 拉'),
        (0, '❓ 暂无评级'),
    ]
    
    restaurant = models.ForeignKey(
        Restaurant, 
        on_delete=models.CASCADE, 
        related_name='dishes',
        verbose_name="所属餐厅"
    )
    name = models.CharField("菜品名称", max_length=100)
    price = models.DecimalField("价格", max_digits=6, decimal_places=2)
    image = models.ImageField("菜品图片", upload_to='dishes/', blank=True)
    description = models.TextField("菜品描述", blank=True)
    
    # 官方评分与评价
    rating_level = models.IntegerField("官方评级", choices=RATING_CHOICES, default=0)
    official_comment = models.TextField("官方点评", blank=True, help_text="管理员对该菜品的锐评")
    
    # 标识
    is_recommended = models.BooleanField("是否推荐", default=True)
    is_certified = models.BooleanField("官方认证菜品", default=False, help_text="经过平台认证的招牌菜品")
    is_signature = models.BooleanField("招牌菜", default=False, help_text="餐厅的招牌/必点菜品")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        tags = []
        if self.is_certified:
            tags.append("认证")
        if self.is_signature:
            tags.append("招牌")
        tag_str = f" [{'/'.join(tags)}]" if tags else ""
        return f"{self.name}{tag_str} - ¥{self.price}"
    
    @property
    def rating_display(self):
        """返回评级的显示文本（不含emoji）"""
        mapping = {5: '人上人', 4: '顶尖', 3: '夯', 2: 'NPC', 1: '拉', 0: '暂无评级'}
        return mapping.get(self.rating_level, '暂无评级')
    
    @property
    def user_average_rating(self):
        """计算用户平均评分"""
        reviews = self.dish_reviews.filter(status='approved')
        if reviews.exists():
            return round(reviews.aggregate(models.Avg('rating'))['rating__avg'], 1)
        return None
    
    class Meta:
        verbose_name = "菜品"
        verbose_name_plural = "菜品管理"
        ordering = ['-is_signature', '-is_certified', '-rating_level']


class DishReview(models.Model):
    """菜品评价模型"""
    
    STATUS_CHOICES = [
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已驳回'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="评价用户")
    dish = models.ForeignKey(
        Dish, 
        on_delete=models.CASCADE, 
        related_name='dish_reviews',
        verbose_name="评价菜品"
    )
    
    rating = models.IntegerField("打分", validators=[MinValueValidator(1), MaxValueValidator(5)])
    content = models.TextField("评价内容")
    image = models.ImageField("评价配图", upload_to='dish_reviews/', blank=True)
    
    status = models.CharField("审核状态", max_length=20, choices=STATUS_CHOICES, default='pending')
    
    created_at = models.DateTimeField("评价时间", auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} 评 {self.dish.name} - {self.rating}星"
    
    class Meta:
        verbose_name = "菜品评价"
        verbose_name_plural = "菜品评价审核"
        ordering = ['-created_at']


class Review(models.Model):
    """用户评价模型 (UGC)"""
    
    STATUS_CHOICES = [
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已驳回'),
        ('featured', '精选'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="评价用户")
    restaurant = models.ForeignKey(
        Restaurant, 
        on_delete=models.CASCADE, 
        related_name='reviews',
        verbose_name="评价餐厅"
    )
    
    rating = models.IntegerField("用户打分", validators=[MinValueValidator(1), MaxValueValidator(5)])
    content = models.TextField("评价内容")
    images = models.JSONField("评价配图", default=list, blank=True, help_text="图片URL列表")
    
    status = models.CharField("审核状态", max_length=20, choices=STATUS_CHOICES, default='pending')
    reject_reason = models.CharField("驳回原因", max_length=200, blank=True)
    
    # 认证评论家标识
    is_certified_review = models.BooleanField("认证评论家评价", default=False)
    
    created_at = models.DateTimeField("评价时间", auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} 评 {self.restaurant.name} - {self.rating}星"
    
    class Meta:
        verbose_name = "用户评价"
        verbose_name_plural = "评价审核"
        ordering = ['-created_at']


class Favorite(models.Model):
    """收藏模型"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "收藏"
        verbose_name_plural = "收藏管理"
        unique_together = ['user', 'restaurant']  # 防止重复收藏
