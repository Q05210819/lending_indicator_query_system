from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Menu, UserGroup
from .serializers import MenuSerializer, UserGroupSerializer


class MenuViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.all()
    serializer_class = MenuSerializer
    
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """获取菜单树"""
        menus = Menu.objects.filter(parent=None, is_active=True)
        serializer = self.get_serializer(menus, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def user_menus(self, request):
        """获取当前用户的菜单"""
        user = request.user
        if user.role == 'admin':
            menus = Menu.objects.filter(parent=None, is_active=True)
        else:
            # 获取用户所属组的菜单
            groups = user.user_groups.all()
            menu_ids = set()
            for group in groups:
                menu_ids.update(group.menus.values_list('id', flat=True))
            menus = Menu.objects.filter(id__in=menu_ids, parent=None, is_active=True)
        
        serializer = self.get_serializer(menus, many=True)
        return Response(serializer.data)


class UserGroupViewSet(viewsets.ModelViewSet):
    queryset = UserGroup.objects.all()
    serializer_class = UserGroupSerializer
    
    @action(detail=True, methods=['post'])
    def assign_menus(self, request, pk=None):
        """分配菜单权限"""
        group = self.get_object()
        menu_ids = request.data.get('menu_ids', [])
        group.menus.set(menu_ids)
        return Response({'message': '权限分配成功'})
    
    @action(detail=True, methods=['post'])
    def assign_users(self, request, pk=None):
        """分配用户"""
        group = self.get_object()
        user_ids = request.data.get('user_ids', [])
        group.users.set(user_ids)
        return Response({'message': '用户分配成功'})
