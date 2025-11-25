from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from .models import Company, CaseInfo, RiskIndicator, CompanyRatingBasis
from .serializers import (
    CompanySerializer, CompanyListSerializer, CaseInfoSerializer,
    CompanyRatingBasisSerializer, CompanyRatingBasisListSerializer
)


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


class CompanyRatingBasisViewSet(viewsets.ReadOnlyModelViewSet):
    """企业评级基础数据视图集（只读 - 性能优化）"""
    queryset = CompanyRatingBasis.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'usc_code', 'f_ren']  # 减少搜索字段，提高性能
    ordering_fields = ['created_at', 'est_date', 'li_an_3', 'zhi_3', 'zhuce_money']
    ordering = ['-id']  # 使用主键排序，比立案次数快
    
    def get_queryset(self):
        """优化查询集 - 只查询必要的字段"""
        queryset = CompanyRatingBasis.objects.only(
            'id', 'name', 'f_ren', 'zhuce_money', 'qiye_type',
            'usc_code', 'li_an_3', 'zhi_3', 'est_date'
        )
        
        # 企业名称模糊查询
        name = self.request.query_params.get('name', None)
        if name:
            queryset = queryset.filter(name__icontains=name)
        
        # 法人代表模糊查询
        legal_person = self.request.query_params.get('legal_person', None)
        if legal_person:
            queryset = queryset.filter(f_ren__icontains=legal_person)
        
        # 统一社会信用代码查询
        usc_code = self.request.query_params.get('usc_code', None)
        if usc_code:
            queryset = queryset.filter(usc_code__icontains=usc_code)
        
        return queryset

    
    def get_serializer_class(self):
        if self.action == 'list':
            return CompanyRatingBasisListSerializer
        return CompanyRatingBasisSerializer
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取统计信息"""
        queryset = self.filter_queryset(self.get_queryset())
        
        from django.db.models import Sum, Avg, Count
        
        stats = queryset.aggregate(
            total_count=Count('id'),
            total_capital=Sum('zhuce_money'),
            avg_capital=Avg('zhuce_money'),
            total_cases=Sum('s_an_3'),
            total_filings=Sum('li_an_3'),
            total_executions=Sum('zhi_3'),
        )
        
        # 风险等级分布
        low_risk = queryset.filter(li_an_3=0, zhi_3=0).count()
        medium_risk = queryset.filter(li_an_3__gt=0, li_an_3__lte=5).count()
        high_risk = queryset.filter(li_an_3__gt=5).count()
        
        return Response({
            'total_count': stats['total_count'],
            'total_capital': float(stats['total_capital'] or 0),
            'avg_capital': float(stats['avg_capital'] or 0),
            'total_cases': stats['total_cases'] or 0,
            'total_filings': stats['total_filings'] or 0,
            'total_executions': stats['total_executions'] or 0,
            'risk_distribution': {
                'low': low_risk,
                'medium': medium_risk,
                'high': high_risk
            }
        })
    
    @action(detail=True, methods=['get'])
    def risk_analysis(self, request, pk=None):
        """获取企业风险分析（基于新的评估逻辑）"""
        company = self.get_object()
        
        # 计算各维度累计值（处理None值）
        cai_total = (company.cai_1 or 0) + (company.cai_2 or 0) + (company.cai_3 or 0)
        zhi_total = (company.zhi_1 or 0) + (company.zhi_2 or 0) + (company.zhi_3 or 0)
        s_an_total = (company.s_an_1 or 0) + (company.s_an_2 or 0) + (company.s_an_3 or 0)
        li_an_total = (company.li_an_1 or 0) + (company.li_an_2 or 0) + (company.li_an_3 or 0)
        
        # 各维度得分计算（归一化到0-100）
        cai_score = min(cai_total * 5, 100)  # 裁判次数得分
        zhi_score = min(zhi_total * 10, 100)  # 被执行次数得分
        s_an_score = min(s_an_total / 10000, 100)  # 涉案金额得分（万元单位转换）
        li_an_score = min(li_an_total * 5, 100)  # 立案次数得分
        
        # 加权计算总分（按照新的评估逻辑）
        total_score = (
            cai_score * 0.25 +  # 裁判次数权重25%
            zhi_score * 0.3 +   # 被执行次数权重30%
            s_an_score * 0.25 + # 涉案金额权重25%
            li_an_score * 0.2   # 立案次数权重20%
        )
        
        # 风险因素列表
        risk_factors = []
        if cai_total > 0:
            risk_factors.append(f'近3年被裁判{cai_total}次（得分：{cai_score:.1f}）')
        if zhi_total > 0:
            risk_factors.append(f'近3年被执行{zhi_total}次（得分：{zhi_score:.1f}）')
        if s_an_total > 0:
            risk_factors.append(f'近3年涉案金额{s_an_total}万元（得分：{s_an_score:.1f}）')
        if li_an_total > 0:
            risk_factors.append(f'近3年立案{li_an_total}次（得分：{li_an_score:.1f}）')
        
        # 风险等级判定
        if total_score < 30:
            risk_level = '低风险'
            risk_color = 'success'
        elif total_score < 60:
            risk_level = '中风险'
            risk_color = 'warning'
        else:
            risk_level = '高风险'
            risk_color = 'danger'
        
        return Response({
            'company_name': company.name,
            'risk_score': round(total_score, 2),
            'risk_level': risk_level,
            'risk_color': risk_color,
            'risk_factors': risk_factors,
            'score_breakdown': {
                'cai_score': round(cai_score, 2),
                'zhi_score': round(zhi_score, 2),
                's_an_score': round(s_an_score, 2),
                'li_an_score': round(li_an_score, 2),
            },
            'indicators': {
                'judgments_1y': company.cai_1 or 0,
                'judgments_2y': company.cai_2 or 0,
                'judgments_3y': company.cai_3 or 0,
                'executions_1y': company.zhi_1 or 0,
                'executions_2y': company.zhi_2 or 0,
                'executions_3y': company.zhi_3 or 0,
                'cases_1y': company.s_an_1 or 0,
                'cases_2y': company.s_an_2 or 0,
                'cases_3y': company.s_an_3 or 0,
                'filings_1y': company.li_an_1 or 0,
                'filings_2y': company.li_an_2 or 0,
                'filings_3y': company.li_an_3 or 0,
            },
            'totals': {
                'judgments_total': cai_total,
                'executions_total': zhi_total,
                'cases_total': s_an_total,
                'filings_total': li_an_total,
            }
        })
