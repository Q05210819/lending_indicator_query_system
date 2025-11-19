from django.db import models
from apps.companies.models import Company
from apps.users.models import User


class RiskAssessment(models.Model):
    """风险评估记录"""
    RISK_LEVEL_CHOICES = (
        ('low', '低风险'),
        ('medium', '中风险'),
        ('high', '高风险'),
    )
    
    SUGGESTION_CHOICES = (
        ('approve', '建议授信'),
        ('review', '谨慎授信'),
        ('reject', '暂缓授信'),
    )
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='assessments')
    assessor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assessments')
    
    risk_score = models.DecimalField('风险得分', max_digits=5, decimal_places=2)
    risk_level = models.CharField('风险等级', max_length=20, choices=RISK_LEVEL_CHOICES)
    suggestion = models.CharField('放贷建议', max_length=20, choices=SUGGESTION_CHOICES)
    
    # 各维度得分
    case_score = models.DecimalField('立案次数得分', max_digits=5, decimal_places=2, default=0)
    amount_score = models.DecimalField('涉案金额得分', max_digits=5, decimal_places=2, default=0)
    execution_score = models.DecimalField('执行记录得分', max_digits=5, decimal_places=2, default=0)
    judgment_score = models.DecimalField('裁判结果得分', max_digits=5, decimal_places=2, default=0)
    
    report_content = models.TextField('评估报告内容', blank=True)
    created_at = models.DateTimeField('评估时间', auto_now_add=True)
    
    class Meta:
        db_table = 'risk_assessment'
        verbose_name = '风险评估'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.company.name} - {self.risk_level}"
