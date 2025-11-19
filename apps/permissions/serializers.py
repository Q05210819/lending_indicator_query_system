from rest_framework import serializers
from .models import Menu, UserGroup


class MenuSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = Menu
        fields = '__all__'
    
    def get_children(self, obj):
        children = obj.children.filter(is_active=True)
        return MenuSerializer(children, many=True).data


class UserGroupSerializer(serializers.ModelSerializer):
    menu_count = serializers.SerializerMethodField()
    user_count = serializers.SerializerMethodField()
    
    class Meta:
        model = UserGroup
        fields = '__all__'
    
    def get_menu_count(self, obj):
        return obj.menus.count()
    
    def get_user_count(self, obj):
        return obj.users.count()
