from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import User
from .serializers import UserSerializer, UserCreateSerializer, UserLoginSerializer


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        if self.action in ['register', 'login']:
            return [AllowAny()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """根据排序参数返回查询集"""
        queryset = User.objects.all()
        
        # 按最近登录时间排序
        sort_by = self.request.query_params.get('sort_by', None)
        if sort_by == 'last_login':
            queryset = queryset.order_by('-last_login')
        elif sort_by == 'created_at':
            queryset = queryset.order_by('-created_at')
        
        # 按状态筛选
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active == 'true')
        
        # 按角色筛选
        role = self.request.query_params.get('role', None)
        if role:
            queryset = queryset.filter(role=role)
        
        return queryset
    
    def create(self, request, *args, **kwargs):
        """创建用户（仅管理员）"""
        if request.user.role != 'admin':
            return Response({'error': '无权限操作'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = UserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': '用户创建成功',
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, *args, **kwargs):
        """更新用户（仅管理员）"""
        if request.user.role != 'admin':
            return Response({'error': '无权限操作'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """删除用户（仅管理员）"""
        if request.user.role != 'admin':
            return Response({'error': '无权限操作'}, status=status.HTTP_403_FORBIDDEN)
        
        user = self.get_object()
        if user.id == request.user.id:
            return Response({'error': '不能删除自己'}, status=status.HTTP_400_BAD_REQUEST)
        
        user.delete()
        return Response({'message': '用户删除成功'}, status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        """用户注册"""
        serializer = UserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': '注册成功',
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """用户登录"""
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password']
            )
            if user:
                if not user.is_active:
                    return Response({'error': '账户已被禁用'}, status=status.HTTP_403_FORBIDDEN)
                
                refresh = RefreshToken.for_user(user)
                user.last_login_ip = request.META.get('REMOTE_ADDR')
                user.save(update_fields=['last_login', 'last_login_ip'])
                
                return Response({
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                    'user': UserSerializer(user).data
                })
            return Response({'error': '用户名或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        """用户登出"""
        return Response({'message': '登出成功'})
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """获取当前用户信息"""
        return Response(UserSerializer(request.user).data)
    
    @action(detail=True, methods=['post'])
    def toggle_status(self, request, pk=None):
        """切换用户状态（启用/禁用）"""
        if request.user.role != 'admin':
            return Response({'error': '无权限操作'}, status=status.HTTP_403_FORBIDDEN)
        
        user = self.get_object()
        if user.id == request.user.id:
            return Response({'error': '不能禁用自己'}, status=status.HTTP_400_BAD_REQUEST)
        
        user.is_active = not user.is_active
        user.save()
        
        return Response({
            'message': f'用户已{"启用" if user.is_active else "禁用"}',
            'user': UserSerializer(user).data
        })
    
    @action(detail=True, methods=['post'])
    def reset_password(self, request, pk=None):
        """重置用户密码（仅管理员）"""
        if request.user.role != 'admin':
            return Response({'error': '无权限操作'}, status=status.HTTP_403_FORBIDDEN)
        
        user = self.get_object()
        new_password = request.data.get('password', '123456')
        user.set_password(new_password)
        user.save()
        
        return Response({'message': '密码重置成功'})
    
    @action(detail=False, methods=['post'])
    def batch_delete(self, request):
        """批量删除用户（仅管理员）"""
        if request.user.role != 'admin':
            return Response({'error': '无权限操作'}, status=status.HTTP_403_FORBIDDEN)
        
        user_ids = request.data.get('user_ids', [])
        if request.user.id in user_ids:
            return Response({'error': '不能删除自己'}, status=status.HTTP_400_BAD_REQUEST)
        
        deleted_count = User.objects.filter(id__in=user_ids).delete()[0]
        return Response({'message': f'成功删除 {deleted_count} 个用户'})
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """用户统计信息"""
        total_users = User.objects.count()
        active_users = User.objects.filter(is_active=True).count()
        admin_users = User.objects.filter(role='admin').count()
        normal_users = User.objects.filter(role='user').count()
        
        return Response({
            'total_users': total_users,
            'active_users': active_users,
            'inactive_users': total_users - active_users,
            'admin_users': admin_users,
            'normal_users': normal_users
        })
    
    @action(detail=False, methods=['put'])
    def update_profile(self, request):
        """更新当前用户信息"""
        user = request.user
        
        # 更新基本信息
        if 'email' in request.data:
            user.email = request.data['email']
        if 'phone' in request.data:
            user.phone = request.data['phone']
        user.save()
        
        # 更新个人资料
        if 'profile' in request.data:
            from .models import UserProfile
            profile, created = UserProfile.objects.get_or_create(user=user)
            profile_data = request.data['profile']
            
            if 'avatar' in profile_data:
                profile.avatar = profile_data['avatar']
            if 'department' in profile_data:
                profile.department = profile_data['department']
            if 'position' in profile_data:
                profile.position = profile_data['position']
            profile.save()
        
        return Response({
            'message': '个人信息更新成功',
            'user': UserSerializer(user).data
        })
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """修改当前用户密码"""
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        
        if not old_password or not new_password:
            return Response({'error': '请提供旧密码和新密码'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证旧密码
        if not user.check_password(old_password):
            return Response({'error': '当前密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证新密码长度
        if len(new_password) < 6:
            return Response({'error': '新密码长度至少6位'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 设置新密码
        user.set_password(new_password)
        user.save()
        
        return Response({'message': '密码修改成功'})
