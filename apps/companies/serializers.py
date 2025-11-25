from rest_framework import serializers
from .models import Company, CaseInfo, RiskIndicator, CompanyRatingBasis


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


class CompanyRatingBasisSerializer(serializers.ModelSerializer):
    """企业评级基础数据序列化器（完整版）"""
    
    class Meta:
        model = CompanyRatingBasis
        fields = '__all__'


class CompanyRatingBasisListSerializer(serializers.ModelSerializer):
    """企业评级基础数据列表序列化器（简化版 - 性能优化）"""
    
    # 只返回必要的字段，减少序列化时间
    class Meta:
        model = CompanyRatingBasis
        fields = [
            'id', 'name', 'f_ren', 'zhuce_money', 'qiye_type',
            'usc_code', 'li_an_3', 'zhi_3', 'est_date'
        ]
    
    def to_representation(self, instance):
        """优化的序列化方法 - 快速计算风险等级"""
        data = super().to_representation(instance)
        
        # 快速计算风险等级（只使用近3年数据，避免复杂计算）
        li_an_3 = instance.li_an_3 or 0
        zhi_3 = instance.zhi_3 or 0
        
        # 简化的风险等级判定（基于立案和执行次数）
        if li_an_3 == 0 and zhi_3 == 0:
            data['risk_level'] = '低风险'
        elif li_an_3 <= 5 and zhi_3 <= 3:
            data['risk_level'] = '中风险'
        else:
            data['risk_level'] = '高风险'
        
        return data
