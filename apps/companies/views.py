from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from .models import Company, CaseInfo, RiskIndicator
from .serializers import CompanySerializer, CompanyListSerializer, CaseInfoSerializer


class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['firm_category', 'status']
    search_fields = ['name', 'credit_code', 'legal_person']
    ordering_fields = ['created_at', 'establishment_date']
    
    def get_queryset(self):
        """自定义查询集，支持模糊查询"""
        queryset = Company.objects.all()
        
        # 企业名称模糊查询
        name = self.request.query_params.get('name', None)
        if name:
            queryset = queryset.filter(name__icontains=name)
        
        # 法人代表模糊查询
        legal_person = self.request.query_params.get('legal_person', None)
        if legal_person:
            queryset = queryset.filter(legal_person__icontains=legal_person)
        
        # 注册资金模糊查询
        registered_capital = self.request.query_params.get('registered_capital', None)
        if registered_capital:
            queryset = queryset.filter(registered_capital__icontains=registered_capital)
        
        # 企业类型精确查询
        firm_category = self.request.query_params.get('firm_category', None)
        if firm_category:
            queryset = queryset.filter(firm_category=firm_category)
        
        return queryset
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CompanyListSerializer
        return CompanySerializer
    
    @action(detail=True, methods=['get'])
    def cases(self, request, pk=None):
        """获取企业立案信息"""
        company = self.get_object()
        cases = company.cases.all()
        serializer = CaseInfoSerializer(cases, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def rating_basis(self, request):
        """获取企业评级基础数据（带缓存）"""
        from .cache_service import StatisticsCache
        
        # 从缓存获取数据
        data = StatisticsCache.get_rating_basis_list(limit=100)
        
        return Response(data)
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def statistics(self, request):
        """获取统计数据（带缓存）- 基于CompanyRatingBasis表"""
        from .cache_service import StatisticsCache
        
        # 从缓存获取统计数据
        stats_data = StatisticsCache.get_statistics()
        
        # 获取最近企业列表
        recent_data = StatisticsCache.get_recent_companies(limit=10)
        
        # 合并数据
        stats_data['recent_companies'] = recent_data
        
        return Response(stats_data)
    
    @action(detail=False, methods=['post'])
    def refresh_cache(self, request):
        """手动刷新缓存（管理员功能）"""
        from .cache_service import StatisticsCache
        
        # 检查管理员权限
        if not request.user.is_staff and request.user.role != 'admin':
            return Response(
                {'error': '权限不足'},
                status=403
            )
        
        result = StatisticsCache.refresh_all_cache()
        return Response(result)
    
    @action(detail=False, methods=['post'])
    def import_data(self, request):
        """批量导入企业数据"""
        import csv
        from decimal import Decimal, InvalidOperation
        from datetime import datetime
        from io import TextIOWrapper
        
        file = request.FILES.get('file')
        if not file:
            return Response({'error': '请上传文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not file.name.endswith('.csv'):
            return Response({'error': '只支持 CSV 文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # 读取 CSV 文件
            file_wrapper = TextIOWrapper(file.file, encoding='utf-8-sig')
            reader = csv.DictReader(file_wrapper)
            
            success_count = 0
            error_count = 0
            errors = []
            
            for row in reader:
                try:
                    # 解析数据
                    credit_code = row.get('usc_code', '').strip()
                    if not credit_code:
                        continue
                    
                    # 检查是否已存在
                    if Company.objects.filter(credit_code=credit_code).exists():
                        continue
                    
                    # 解析日期
                    def parse_date(date_str):
                        if not date_str or date_str.strip() == '':
                            return None
                        try:
                            return datetime.strptime(date_str.strip(), '%Y-%m-%d').date()
                        except:
                            return None
                    
                    # 解析金额
                    def parse_decimal(value_str):
                        if not value_str or value_str.strip() == '':
                            return None
                        try:
                            cleaned = ''.join(c for c in value_str if c.isdigit() or c in '.-')
                            return Decimal(cleaned) if cleaned else None
                        except:
                            return None
                    
                    # 创建企业
                    company = Company.objects.create(
                        name=row.get('firm_name', '').strip(),
                        credit_code=credit_code,
                        legal_person=row.get('legal_rep', '').strip(),
                        registered_capital=parse_decimal(row.get('reg_cap')),
                        establishment_date=parse_date(row.get('est_date')),
                        business_scope=row.get('ope_scope', '').strip(),
                        company_type=row.get('firm_type', '').strip() or '有限责任公司',
                        status='在营' if row.get('ope_status') == '1' else '注销',
                        province='重庆市' if row.get('province', '').startswith('500') else '',
                        city='重庆市' if row.get('city', '').startswith('5001') else '',
                        district=row.get('district', ''),
                        address=row.get('reg_address', '').strip() or row.get('ope_address', '').strip(),
                        longitude=parse_decimal(row.get('gd_longitude')),
                        latitude=parse_decimal(row.get('gd_latitude')),
                    )
                    
                    # 创建默认风险指标
                    RiskIndicator.objects.create(company=company)
                    
                    success_count += 1
                    
                except Exception as e:
                    error_count += 1
                    errors.append(f"{row.get('firm_name', 'Unknown')}: {str(e)}")
            
            return Response({
                'message': '导入完成',
                'success_count': success_count,
                'error_count': error_count,
                'errors': errors[:10]  # 只返回前10个错误
            })
            
        except Exception as e:
            return Response(
                {'error': f'导入失败: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CaseInfoViewSet(viewsets.ModelViewSet):
    queryset = CaseInfo.objects.all()
    serializer_class = CaseInfoSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['company', 'role', 'case_status']
    search_fields = ['case_number', 'case_reason', 'court']
