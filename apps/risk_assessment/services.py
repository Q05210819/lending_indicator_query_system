from decimal import Decimal
from .models import RiskAssessment


class RiskAssessmentService:
    """风险评估服务"""
    
    def assess_company(self, company, user):
        """评估企业风险"""
        risk_indicator = getattr(company, 'risk_indicator', None)
        
        if not risk_indicator:
            # 如果没有风险指标，创建默认值
            from apps.companies.models import RiskIndicator
            risk_indicator = RiskIndicator.objects.create(company=company)
        
        # 计算各维度得分
        case_score = self._calculate_case_score(risk_indicator)
        amount_score = self._calculate_amount_score(risk_indicator)
        execution_score = self._calculate_execution_score(risk_indicator)
        judgment_score = self._calculate_judgment_score(risk_indicator)
        
        # 计算总分（加权平均）
        risk_score = (
            case_score * Decimal('0.3') +
            amount_score * Decimal('0.3') +
            execution_score * Decimal('0.25') +
            judgment_score * Decimal('0.15')
        )
        
        # 确定风险等级
        risk_level = self._determine_risk_level(risk_score)
        
        # 生成建议
        suggestion = self._generate_suggestion(risk_level, risk_score)
        
        # 创建评估记录
        assessment = RiskAssessment.objects.create(
            company=company,
            assessor=user,
            risk_score=risk_score,
            risk_level=risk_level,
            suggestion=suggestion,
            case_score=case_score,
            amount_score=amount_score,
            execution_score=execution_score,
            judgment_score=judgment_score,
            report_content=self._generate_report_content(company, risk_indicator, risk_score)
        )
        
        return assessment
    
    def _calculate_case_score(self, indicator):
        """计算立案次数得分（次数越多，得分越低）"""
        count = indicator.case_count_3y
        if count == 0:
            return Decimal('100')
        elif count <= 2:
            return Decimal('80')
        elif count <= 5:
            return Decimal('60')
        elif count <= 10:
            return Decimal('40')
        else:
            return Decimal('20')
    
    def _calculate_amount_score(self, indicator):
        """计算涉案金额得分（金额越大，得分越低）"""
        amount = float(indicator.case_amount_3y)
        if amount == 0:
            return Decimal('100')
        elif amount <= 100000:
            return Decimal('80')
        elif amount <= 500000:
            return Decimal('60')
        elif amount <= 1000000:
            return Decimal('40')
        else:
            return Decimal('20')
    
    def _calculate_execution_score(self, indicator):
        """计算执行记录得分"""
        count = indicator.execution_count_3y
        if count == 0:
            return Decimal('100')
        elif count <= 1:
            return Decimal('70')
        elif count <= 3:
            return Decimal('50')
        else:
            return Decimal('30')
    
    def _calculate_judgment_score(self, indicator):
        """计算裁判结果得分"""
        count = indicator.judgment_count_3y
        if count == 0:
            return Decimal('100')
        elif count <= 2:
            return Decimal('75')
        elif count <= 5:
            return Decimal('50')
        else:
            return Decimal('25')
    
    def _determine_risk_level(self, score):
        """确定风险等级"""
        if score >= 70:
            return 'low'
        elif score >= 40:
            return 'medium'
        else:
            return 'high'
    
    def _generate_suggestion(self, risk_level, score):
        """生成放贷建议"""
        if risk_level == 'low' and score >= 80:
            return 'approve'
        elif risk_level == 'high' or score < 40:
            return 'reject'
        else:
            return 'review'
    
    def _generate_report_content(self, company, indicator, score):
        """生成报告内容"""
        return f"""
企业风险评估报告

一、企业基本信息
企业名称：{company.name}
社会信用代码：{company.credit_code}
法人代表：{company.legal_person}
成立日期：{company.establishment_date}

二、风险指标分析
近3年立案次数：{indicator.case_count_3y}
近3年涉案金额：{indicator.case_amount_3y}元
近3年被执行次数：{indicator.execution_count_3y}
近3年裁判次数：{indicator.judgment_count_3y}

三、风险评估结论
综合风险得分：{score}分
风险等级：{'低风险' if score >= 70 else '中风险' if score >= 40 else '高风险'}
        """
    
    def generate_pdf_report(self, assessment):
        """生成 PDF 报告"""
        # TODO: 使用 reportlab 生成 PDF
        return f"/reports/{assessment.id}.pdf"
