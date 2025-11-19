from django.db import models
from apps.users.models import User


class Menu(models.Model):
    """菜单权限"""
    name = models.CharField('菜单名称', max_length=100)
    path = models.CharField('路由路径', max_length=255)
    icon = models.CharField('图标', max_length=100, blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    sort_order = models.IntegerField('排序', default=0)
    is_external = models.BooleanField('外部链接', default=False)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'sys_menu'
        verbose_name = '菜单'
        verbose_name_plural = verbose_name
        ordering = ['sort_order']
    
    def __str__(self):
        return self.name


class UserGroup(models.Model):
    """用户组"""
    name = models.CharField('组名', max_length=100, unique=True)
    description = models.TextField('描述', blank=True)
    menus = models.ManyToManyField(Menu, related_name='user_groups', blank=True)
    users = models.ManyToManyField(User, related_name='user_groups', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'sys_user_group'
        verbose_name = '用户组'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return self.name
