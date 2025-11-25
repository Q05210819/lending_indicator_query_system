from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import AIAnalysisRecord
from .serializers import AIAnalysisInputSerializer, AIAnalysisRecordSerializer
from .services import ZhipuAIService


class AIAnalysisViewSet(viewsets.ModelViewSet):
    """AI分析视图集"""
    queryset = AIAnalysisRecord.objects.all()
    serializer_class = AIAnalysisRecordSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        返回查询集
        - 管理员：返回所有记录
        - 普通用户：只返回自己的记录
        """
        if self.request.user.role == 'admin':
            return AIAnalysisRecord.objects.all().select_related('user')
        return AIAnalysisRecord.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def analyze(self, request):
        """
        AI智能分析接口
        
        支持两种方式：
        1. 直接传入企业ID（从CompanyRatingBasis表获取数据）
        2. 手动输入企业信息
        
        POST /api/ai-analysis/analyze/
        方式1: { "company_id": 123 }
        方式2: {
            "company_name": "重庆某某科技有限公司",
            "registered_capital": 500,
            "establishment_date": "2018-01-01",
            "business_scope": "软件开发、技术服务",
            "cai_1": 1, "cai_2": 2, "cai_3": 3,
            "zhi_1": 0, "zhi_2": 1, "zhi_3": 2,
            "s_an_1": 1000, "s_an_2": 2000, "s_an_3": 5000,
            "li_an_1": 2, "li_an_2": 3, "li_an_3": 5
        }
        """
        from apps.companies.models import CompanyRatingBasis
        
        company_data = {}
        company_id = request.data.get('company_id')
        
        # 方式1：从CompanyRatingBasis表获取数据
        if company_id:
            try:
                company = CompanyRatingBasis.objects.get(id=company_id)
                company_data = {
                    'company_name': company.name,
                    'registered_capital': float(company.zhuce_money or company.reg_cap or 0),
                    'establishment_date': str(company.est_date) if company.est_date else '',
                    'business_scope': company.jing_fan or company.ope_scope or '',
                    'cai_1': company.cai_1 or 0,
                    'cai_2': company.cai_2 or 0,
                    'cai_3': company.cai_3 or 0,
                    'zhi_1': company.zhi_1 or 0,
                    'zhi_2': company.zhi_2 or 0,
                    'zhi_3': company.zhi_3 or 0,
                    's_an_1': company.s_an_1 or 0,
                    's_an_2': company.s_an_2 or 0,
                    's_an_3': company.s_an_3 or 0,
                    'li_an_1': company.li_an_1 or 0,
                    'li_an_2': company.li_an_2 or 0,
                    'li_an_3': company.li_an_3 or 0,
                }
            except CompanyRatingBasis.DoesNotExist:
                return Response(
                    {'error': '企业不存在'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # 方式2：使用手动输入的数据
            input_serializer = AIAnalysisInputSerializer(data=request.data)
            if not input_serializer.is_valid():
                return Response(
                    {'error': '输入数据验证失败', 'details': input_serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST
                )
            company_data = input_serializer.validated_data
        
        # 调用AI服务
        ai_service = ZhipuAIService()
        ai_result = ai_service.analyze_lending_risk(company_data)
        
        if not ai_result.get('success'):
            return Response(
                {'error': 'AI分析失败', 'detail': ai_result.get('error')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # 提取关键信息
        risk_info = ai_service.extract_risk_info(ai_result)
        
        # 保存分析记录
        record = AIAnalysisRecord.objects.create(
            user=request.user,
            company_name=company_data.get('company_name'),
            registered_capital=company_data.get('registered_capital'),
            establishment_date=company_data.get('establishment_date'),
            business_scope=company_data.get('business_scope', ''),
            case_count_1y=company_data.get('li_an_1', 0),
            case_amount_1y=company_data.get('s_an_1', 0),
            execution_count_1y=company_data.get('zhi_1', 0),
            judgment_count_1y=company_data.get('cai_1', 0),
            ai_response=ai_result['content'],
            risk_level=risk_info['risk_level'],
            lending_suggestion=risk_info['lending_suggestion']
        )
        
        # 返回结果
        return Response({
            'success': True,
            'record_id': record.id,
            'analysis': ai_result['content'],
            'risk_level': risk_info['risk_level'],
            'lending_suggestion': risk_info['lending_suggestion'],
            'usage': ai_result.get('usage', {})
        })
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """
        获取分析历史记录
        
        GET /api/ai-analysis/history/
        """
        records = self.get_queryset()[:20]  # 最近20条
        serializer = self.get_serializer(records, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def all_records(self, request):
        """
        管理员查看所有分析记录
        
        GET /api/ai-analysis/all_records/
        """
        # 检查是否是管理员
        if request.user.role != 'admin':
            return Response(
                {'error': '无权限访问'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # 获取所有记录，支持分页和筛选
        queryset = AIAnalysisRecord.objects.all().select_related('user')
        
        # 按用户筛选
        user_id = request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # 按风险等级筛选
        risk_level = request.query_params.get('risk_level')
        if risk_level:
            queryset = queryset.filter(risk_level=risk_level)
        
        # 按放贷建议筛选
        lending_suggestion = request.query_params.get('lending_suggestion')
        if lending_suggestion:
            queryset = queryset.filter(lending_suggestion=lending_suggestion)
        
        # 按企业名称搜索
        company_name = request.query_params.get('company_name')
        if company_name:
            queryset = queryset.filter(company_name__icontains=company_name)
        
        # 按时间范围筛选
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(created_at__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__lte=end_date)
        
        # 排序
        queryset = queryset.order_by('-created_at')
        
        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        管理员查看统计信息
        
        GET /api/ai-analysis/statistics/
        """
        # 检查是否是管理员
        if request.user.role != 'admin':
            return Response(
                {'error': '无权限访问'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        from django.db.models import Count, Sum
        
        # 总分析次数
        total_count = AIAnalysisRecord.objects.count()
        
        # 按风险等级统计
        risk_stats = AIAnalysisRecord.objects.values('risk_level').annotate(
            count=Count('id')
        ).order_by('risk_level')
        
        # 按放贷建议统计
        suggestion_stats = AIAnalysisRecord.objects.values('lending_suggestion').annotate(
            count=Count('id')
        ).order_by('lending_suggestion')
        
        # 按用户统计
        user_stats = AIAnalysisRecord.objects.values(
            'user__username', 'user_id'
        ).annotate(
            count=Count('id')
        ).order_by('-count')[:10]  # 前10名用户
        
        # 按日期统计（最近7天）
        from datetime import datetime, timedelta
        seven_days_ago = datetime.now() - timedelta(days=7)
        daily_stats = AIAnalysisRecord.objects.filter(
            created_at__gte=seven_days_ago
        ).extra(
            select={'day': 'DATE(created_at)'}
        ).values('day').annotate(
            count=Count('id')
        ).order_by('day')
        
        return Response({
            'total_count': total_count,
            'risk_stats': list(risk_stats),
            'suggestion_stats': list(suggestion_stats),
            'user_stats': list(user_stats),
            'daily_stats': list(daily_stats)
        })
    
    def retrieve(self, request, pk=None):
        """
        获取单个分析记录详情（重写默认的 retrieve 方法）
        
        GET /api/ai-analysis/{id}/
        """
        try:
            print(f"[DEBUG] retrieve 方法被调用，ID: {pk}")
            print(f"[DEBUG] 当前用户: {request.user}")
            
            record = self.get_object()
            print(f"[DEBUG] 找到记录: {record.id} - {record.company_name}")
            
            serializer = self.get_serializer(record)
            print(f"[DEBUG] 序列化成功")
            
            return Response(serializer.data)
        except AIAnalysisRecord.DoesNotExist:
            print(f"[ERROR] 记录不存在: {pk}")
            return Response(
                {'error': '记录不存在'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            print(f"[ERROR] 获取详情失败: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response(
                {'error': f'获取详情失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
