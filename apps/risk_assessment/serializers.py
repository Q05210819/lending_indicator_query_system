from rest_framework import serializers
from .models import RiskAssessment
from apps.companies.serializers import CompanySerializer


class RiskAssessmentSerializer(serializers.ModelSerializer):
    company_info = CompanySerializer(source='company', read_only=True)
    assessor_name = serializers.CharField(source='assessor.username', read_only=True)
    
    class Meta:
        model = RiskAssessment
        fields = '__all__'
