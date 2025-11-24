from rest_framework import serializers
from .models import AIAnalysisRecord


class AIAnalysisInputSerializer(serializers.Serializer):
    """AI分析输入序列化器"""
    company_name = serializers.CharField(required=True, max_length=255, help_text='企业名称')
    registered_capital = serializers.DecimalField(
        required=False, 
        max_digits=20, 
        decimal_places=2, 
        allow_null=True,
        help_text='注册资本(万元)'
    )
    establishment_date = serializers.DateField(
        required=False, 
        allow_null=True,
        help_text='成立时间'
    )
    business_scope = serializers.CharField(
        required=False, 
        allow_blank=True,
        help_text='经营范围'
    )
    case_count_1y = serializers.IntegerField(
        required=False, 
        default=0,
        help_text='近1年立案次数'
    )
    case_amount_1y = serializers.DecimalField(
        required=False, 
        max_digits=15, 
        decimal_places=2, 
        default=0,
        help_text='近1年涉案金额(万元)'
    )
    execution_count_1y = serializers.IntegerField(
        required=False, 
        default=0,
        help_text='近1年被执行次数'
    )
    judgment_count_1y = serializers.IntegerField(
        required=False, 
        default=0,
        help_text='近1年被裁判次数'
    )


class AIAnalysisRecordSerializer(serializers.ModelSerializer):
    """AI分析记录序列化器"""
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = AIAnalysisRecord
        fields = [
            'id', 'user_name', 'company_name', 'registered_capital',
            'establishment_date', 'business_scope', 'case_count_1y',
            'case_amount_1y', 'execution_count_1y', 'judgment_count_1y',
            'ai_response', 'risk_level', 'lending_suggestion', 'created_at'
        ]
        read_only_fields = ['id', 'user_name', 'created_at']
