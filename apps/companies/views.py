from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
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
    
    @action(detail=False, methods=['get'])
    def rating_basis(self, request):
        """获取企业评级基础数据"""
        from .models import CompanyRatingBasis
        
        # 获取前100条数据用于大屏展示
        companies = CompanyRatingBasis.objects.all().order_by('-li_an_3')[:100]
        
        data = []
        for company in companies:
            data.append({
                'id': company.id,
                'company_id': company.company_id,
                'name': company.name,
                'f_ren': company.f_ren,
                'li_an_1': company.li_an_1,
                'li_an_2': company.li_an_2,
                'li_an_3': company.li_an_3,
                'zhi_1': company.zhi_1,
                'zhi_2': company.zhi_2,
                'zhi_3': company.zhi_3,
                'zhuce_money': float(company.zhuce_money) if company.zhuce_money else 0
            })
        
        return Response(data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取统计数据 - 基于CompanyRatingBasis表"""
        from django.db.models import Sum, Count, Q
        from decimal import Decimal
        from .models import CompanyRatingBasis
        
        # 企业总数（从CompanyRatingBasis表）
        total_companies = CompanyRatingBasis.objects.count()
        
        # 授信企业数（有立案记录的企业）
        credit_companies = CompanyRatingBasis.objects.filter(li_an_3__gt=0).count()
        
        # 实施企业数（有执行记录的企业）
        execution_companies = CompanyRatingBasis.objects.filter(zhi_3__gt=0).count()
        
        # 统计汇总数据
        rating_stats = CompanyRatingBasis.objects.aggregate(
            total_judgment_1y=Sum('cai_1'),
            total_judgment_2y=Sum('cai_2'),
            total_judgment_3y=Sum('cai_3'),
            total_case_1y=Sum('s_an_1'),
            total_case_2y=Sum('s_an_2'),
            total_case_3y=Sum('s_an_3'),
            total_filing_1y=Sum('li_an_1'),
            total_filing_2y=Sum('li_an_2'),
            total_filing_3y=Sum('li_an_3'),
            total_execution_1y=Sum('zhi_1'),
            total_execution_2y=Sum('zhi_2'),
            total_execution_3y=Sum('zhi_3'),
            total_registered_capital=Sum('zhuce_money')
        )
        
        # 最近的企业（按立案次数排序）
        recent_companies = CompanyRatingBasis.objects.order_by('-li_an_3', '-id')[:10]
        recent_data = []
        for idx, company in enumerate(recent_companies, 1):
            recent_data.append({
                'id': company.id_num or company.id,
                'name': company.name,
                'year1': company.li_an_1,
                'year2': company.li_an_2,
                'year3': company.li_an_3,
            })
        
        return Response({
            'total_companies': total_companies,
            'credit_companies': credit_companies,
            'execution_companies': execution_companies,
            'total_registered_capital': float(rating_stats['total_registered_capital'] or 0),
            # 近1年数据
            'total_judgment_1y': rating_stats['total_judgment_1y'] or 0,
            'total_case_1y': rating_stats['total_case_1y'] or 0,
            'total_filing_1y': rating_stats['total_filing_1y'] or 0,
            'total_execution_1y': rating_stats['total_execution_1y'] or 0,
            # 近2年数据
            'total_judgment_2y': rating_stats['total_judgment_2y'] or 0,
            'total_case_2y': rating_stats['total_case_2y'] or 0,
            'total_filing_2y': rating_stats['total_filing_2y'] or 0,
            'total_execution_2y': rating_stats['total_execution_2y'] or 0,
            # 近3年数据
            'total_judgment_3y': rating_stats['total_judgment_3y'] or 0,
            'total_case_3y': rating_stats['total_case_3y'] or 0,
            'total_filing_3y': rating_stats['total_filing_3y'] or 0,
            'total_execution_3y': rating_stats['total_execution_3y'] or 0,
            'recent_companies': recent_data
        })
    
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
