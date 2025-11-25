from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from apps.companies.models import Company
from .models import RiskAssessment
from .serializers import RiskAssessmentSerializer
from .services import RiskAssessmentService


class RiskAssessmentViewSet(viewsets.ModelViewSet):
    queryset = RiskAssessment.objects.all()
    serializer_class = RiskAssessmentSerializer
    
    @action(detail=False, methods=['post'])
    def assess(self, request):
        """
        执行风险评估
        支持两种方式：
        1. 传入company_id（从Company表）
        2. 传入rating_basis_id（从CompanyRatingBasis表）
        """
        company_id = request.data.get('company_id')
        rating_basis_id = request.data.get('rating_basis_id')
        
        if rating_basis_id:
            # 从CompanyRatingBasis表获取企业信息
            from apps.companies.models import CompanyRatingBasis
            rating_basis = get_object_or_404(CompanyRatingBasis, id=rating_basis_id)
            
            # 查找或创建对应的Company记录
            company = Company.objects.filter(credit_code=rating_basis.usc_code).first()
            if not company:
                company = Company.objects.filter(name=rating_basis.name).first()
            
            if not company:
                # 创建临时Company记录用于评估
                company = Company.objects.create(
                    name=rating_basis.name,
                    credit_code=rating_basis.usc_code or '',
                    legal_person=rating_basis.f_ren or rating_basis.legal_rep or '',
                    registered_capital=rating_basis.zhuce_money or rating_basis.reg_cap,
                    establishment_date=rating_basis.est_date,
                    status='在营' if rating_basis.ope_status == 1 else '注销' if rating_basis.ope_status == 2 else '在营',
                )
        elif company_id:
            company = get_object_or_404(Company, id=company_id)
        else:
            return Response(
                {'error': '请提供company_id或rating_basis_id'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        service = RiskAssessmentService()
        assessment = service.assess_company(company, request.user)
        
        serializer = self.get_serializer(assessment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def export_pdf(self, request, pk=None):
        """导出 PDF 报告"""
        from django.http import HttpResponse
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from io import BytesIO
        
        assessment = self.get_object()
        company = assessment.company
        
        # 创建 PDF
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        
        # 注册中文字体（使用系统字体）
        try:
            # Windows 系统字体路径
            pdfmetrics.registerFont(TTFont('SimSun', 'C:/Windows/Fonts/simsun.ttc'))
            font_name = 'SimSun'
        except:
            # 如果找不到中文字体，使用默认字体
            font_name = 'Helvetica'
        
        # 标题
        p.setFont(font_name, 20)
        p.drawString(200, height - 50, '企业风险评估报告')
        
        # 企业信息
        y = height - 100
        p.setFont(font_name, 12)
        
        lines = [
            f'企业名称: {company.name}',
            f'社会信用代码: {company.credit_code}',
            f'法定代表人: {company.legal_person}',
            f'',
            f'风险评估结果',
            f'综合风险得分: {assessment.risk_score}',
            f'风险等级: {assessment.get_risk_level_display()}',
            f'放贷建议: {assessment.get_suggestion_display()}',
            f'',
            f'各维度得分',
            f'立案次数得分: {assessment.case_score}',
            f'涉案金额得分: {assessment.amount_score}',
            f'执行记录得分: {assessment.execution_score}',
            f'裁判结果得分: {assessment.judgment_score}',
            f'',
            f'评估人: {assessment.assessor.username if assessment.assessor else "系统"}',
            f'评估时间: {assessment.created_at.strftime("%Y-%m-%d %H:%M:%S")}',
        ]
        
        for line in lines:
            p.drawString(50, y, line)
            y -= 25
        
        # 保存 PDF
        p.showPage()
        p.save()
        
        # 获取 PDF 内容
        pdf_content = buffer.getvalue()
        buffer.close()
        
        # 返回 PDF 文件
        response = HttpResponse(pdf_content, content_type='application/pdf')
        filename = f'risk_report_{company.name}_{assessment.id}.pdf'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
