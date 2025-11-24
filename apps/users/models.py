from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """扩展用户模型"""
    ROLE_CHOICES = (
        ('admin', '管理员'),
        ('user', '普通用户'),
    )
    
    email = models.EmailField('邮箱', unique=True)
    phone = models.CharField('手机号', max_length=11, blank=True, null=True)
    role = models.CharField('角色', max_length=20, choices=ROLE_CHOICES, default='user')
    is_active = models.BooleanField('账户状态', default=True)
    last_login_ip = models.GenericIPAddressField('最后登录IP', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'sys_user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.username


class UserProfile(models.Model):
    """用户资料"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.TextField('头像', blank=True, null=True)  # 改为 TextField 支持 base64 图片
    department = models.CharField('部门', max_length=100, blank=True, null=True)
    position = models.CharField('职位', max_length=100, blank=True, null=True)
    
    class Meta:
        db_table = 'sys_user_profile'
        verbose_name = '用户资料'
        verbose_name_plural = verbose_name
