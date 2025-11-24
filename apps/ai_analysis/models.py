from django.db import models
from apps.users.models import User


class AIAnalysisRecord(models.Model):
    """AI分析记录"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    
    # 企业信息
    company_name = models.CharField('企业名称', max_length=255)
    registered_capital = models.DecimalField('注册资本(万元)', max_digits=20, decimal_places=2, null=True, blank=True)
    establishment_date = models.DateField('成立时间', null=True, blank=True)
    business_scope = models.TextField('经营范围', blank=True)
    
    # 风险指标
    case_count_1y = models.IntegerField('近1年立案次数', default=0)
    case_amount_1y = models.DecimalField('近1年涉案金额(万元)', max_digits=15, decimal_places=2, default=0)
    execution_count_1y = models.IntegerField('近1年被执行次数', default=0)
    judgment_count_1y = models.IntegerField('近1年被裁判次数', default=0)
    
    # AI分析结果
    ai_response = models.TextField('AI分析结果')
    risk_level = models.CharField('风险等级', max_length=20, blank=True)
    lending_suggestion = models.CharField('放贷建议', max_length=50, blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'ai_analysis_record'
        verbose_name = 'AI分析记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.company_name} - {self.created_at}"
