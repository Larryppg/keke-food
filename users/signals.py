"""
Django 信号处理

自动创建 UserProfile
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """创建 User 时自动创建对应的 UserProfile"""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """保存 User 时同步保存 UserProfile"""
    if hasattr(instance, 'profile'):
        instance.profile.save()
