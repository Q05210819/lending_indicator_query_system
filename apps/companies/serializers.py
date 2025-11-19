from rest_framework import serializers
from .models import Company, CaseInfo, RiskIndicator


class RiskIndicatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskIndicator
        fields = '__all__'


class CaseInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CaseInfo
        fields = '__all__'


class CompanySerializer(serializers.ModelSerializer):
    risk_indicator = RiskIndicatorSerializer(read_only=True)
    cases = CaseInfoSerializer(many=True, read_only=True)
    
    class Meta:
        model = Company
        fields = '__all__'


class CompanyListSerializer(serializers.ModelSerializer):
    """企业列表序列化器（简化版）"""
    case_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Company
        fields = ['id', 'name', 'credit_code', 'legal_person', 'firm_type',
                  'firm_category', 'city', 'district', 'status', 'registered_capital', 
                  'establishment_date', 'address', 'gd_longitude', 'gd_latitude',
                  'case_count', 'created_at']
    
    def get_case_count(self, obj):
        return obj.cases.count()
