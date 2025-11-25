from decimal import Decimal
from .models import RiskAssessment


class RiskAssessmentService:
    """风险评估服务 - 使用新版评估逻辑"""
    
    def assess_company(self, company, user):
        """
        评估企业风险
        使用新版评估逻辑：基于CompanyRatingBasis表的数据
        """
        # 尝试从CompanyRatingBasis获取数据
        from apps.companies.models import CompanyRatingBasis
        
        try:
            # 根据企业名称或信用代码查找
            rating_basis = CompanyRatingBasis.objects.filter(
                usc_code=company.credit_code
            ).first() or CompanyRatingBasis.objects.filter(
                name=company.name
            ).first()
            
            if rating_basis:
                # 使用CompanyRatingBasis的数据
                cai_1, cai_2, cai_3 = rating_basis.cai_1 or 0, rating_basis.cai_2 or 0, rating_basis.cai_3 or 0
                zhi_1, zhi_2, zhi_3 = rating_basis.zhi_1 or 0, rating_basis.zhi_2 or 0, rating_basis.zhi_3 or 0
                s_an_1, s_an_2, s_an_3 = rating_basis.s_an_1 or 0, rating_basis.s_an_2 or 0, rating_basis.s_an_3 or 0
                li_an_1, li_an_2, li_an_3 = rating_basis.li_an_1 or 0, rating_basis.li_an_2 or 0, rating_basis.li_an_3 or 0
            else:
                # 如果找不到，使用RiskIndicator的数据（兼容旧数据）
                risk_indicator = getattr(company, 'risk_indicator', None)
                if not risk_indicator:
                    from apps.companies.models import RiskIndicator
                    risk_indicator = RiskIndicator.objects.create(company=company)
                
                cai_1 = risk_indicator.judgment_count_1y
                cai_2 = risk_indicator.judgment_count_2y
                cai_3 = risk_indicator.judgment_count_3y
                zhi_1 = risk_indicator.execution_count_1y
                zhi_2 = risk_indicator.execution_count_2y
                zhi_3 = risk_indicator.execution_count_3y
                s_an_1 = float(risk_indicator.case_amount_1y)
                s_an_2 = float(risk_indicator.case_amount_2y)
                s_an_3 = float(risk_indicator.case_amount_3y)
                li_an_1 = risk_indicator.case_count_1y
                li_an_2 = risk_indicator.case_count_2y
                li_an_3 = risk_indicator.case_count_3y
        except Exception as e:
            # 异常情况，使用默认值
            cai_1 = cai_2 = cai_3 = 0
            zhi_1 = zhi_2 = zhi_3 = 0
            s_an_1 = s_an_2 = s_an_3 = 0
            li_an_1 = li_an_2 = li_an_3 = 0
        
        # 使用新版评估逻辑计算各维度得分
        cai_score, zhi_score, s_an_score, li_an_score, risk_score = self._calculate_new_risk_score(
            cai_1, cai_2, cai_3,
            zhi_1, zhi_2, zhi_3,
            s_an_1, s_an_2, s_an_3,
            li_an_1, li_an_2, li_an_3
        )
        
        # 确定风险等级（新版逻辑）
        risk_level = self._determine_risk_level_new(risk_score)
        
        # 生成建议（新版逻辑）
        suggestion = self._generate_suggestion_new(risk_level, risk_score)
        
        # 创建评估记录
        assessment = RiskAssessment.objects.create(
            company=company,
            assessor=user,
            risk_score=risk_score,
            risk_level=risk_level,
            suggestion=suggestion,
            case_score=Decimal(str(li_an_score)),      # 立案得分
            amount_score=Decimal(str(s_an_score)),     # 涉案得分
            execution_score=Decimal(str(zhi_score)),   # 执行得分
            judgment_score=Decimal(str(cai_score)),    # 裁判得分
            report_content=self._generate_report_content_new(
                company, risk_score, risk_level,
                cai_1, cai_2, cai_3,
                zhi_1, zhi_2, zhi_3,
                s_an_1, s_an_2, s_an_3,
                li_an_1, li_an_2, li_an_3,
                cai_score, zhi_score, s_an_score, li_an_score
            )
        )
        
        return assessment
    
    def _calculate_new_risk_score(self, cai_1, cai_2, cai_3, zhi_1, zhi_2, zhi_3, 
                                   s_an_1, s_an_2, s_an_3, li_an_1, li_an_2, li_an_3):
        """
        新版风险评分计算
        返回：(裁判得分, 执行得分, 涉案得分, 立案得分, 总分)
        """
        # 计算各维度累计值
        cai_total = cai_1 + cai_2 + cai_3
        zhi_total = zhi_1 + zhi_2 + zhi_3
        s_an_total = s_an_1 + s_an_2 + s_an_3
        li_an_total = li_an_1 + li_an_2 + li_an_3
        
        # 各维度得分计算（归一化到0-100）
        cai_score = min(cai_total * 5, 100)           # 裁判次数得分
        zhi_score = min(zhi_total * 10, 100)          # 被执行次数得分
        s_an_score = min(s_an_total / 10000, 100)     # 涉案金额得分（万元单位转换）
        li_an_score = min(li_an_total * 5, 100)       # 立案次数得分
        
        # 加权计算总分
        total_score = (
            cai_score * 0.25 +   # 裁判次数权重25%
            zhi_score * 0.3 +    # 被执行次数权重30%
            s_an_score * 0.25 +  # 涉案金额权重25%
            li_an_score * 0.2    # 立案次数权重20%
        )
        
        return (
            round(cai_score, 2),
            round(zhi_score, 2),
            round(s_an_score, 2),
            round(li_an_score, 2),
            Decimal(str(round(total_score, 2)))
        )
    
    def _determine_risk_level_new(self, score):
        """
        确定风险等级（新版逻辑）
        注意：新版逻辑中，分数越高风险越大
        """
        score_float = float(score)
        if score_float < 30:
            return 'low'      # 低风险
        elif score_float < 60:
            return 'medium'   # 中风险
        else:
            return 'high'     # 高风险
    
    def _generate_suggestion_new(self, risk_level, score):
        """
        生成放贷建议（新版逻辑）
        基于风险等级和评分
        """
        score_float = float(score)
        
        if risk_level == 'low' and score_float < 20:
            return 'approve'   # 建议放贷（风险很低）
        elif risk_level == 'high' or score_float >= 70:
            return 'reject'    # 不建议放贷（风险很高）
        else:
            return 'review'    # 谨慎放贷（需要进一步审查）
    
    def _generate_report_content_new(self, company, risk_score, risk_level,
                                      cai_1, cai_2, cai_3,
                                      zhi_1, zhi_2, zhi_3,
                                      s_an_1, s_an_2, s_an_3,
                                      li_an_1, li_an_2, li_an_3,
                                      cai_score, zhi_score, s_an_score, li_an_score):
        """生成报告内容（新版格式）"""
        
        # 计算累计值
        cai_total = cai_1 + cai_2 + cai_3
        zhi_total = zhi_1 + zhi_2 + zhi_3
        s_an_total = s_an_1 + s_an_2 + s_an_3
        li_an_total = li_an_1 + li_an_2 + li_an_3
        
        # 风险等级文本
        risk_level_text = {
            'low': '低风险',
            'medium': '中风险',
            'high': '高风险'
        }.get(risk_level, '未知')
        
        return f"""
═══════════════════════════════════════════════════════
                    企业风险评估报告
═══════════════════════════════════════════════════════

【一、企业基本信息】
企业名称：{company.name}
社会信用代码：{company.credit_code or '未提供'}
法人代表：{company.legal_person or '未提供'}
成立日期：{company.establishment_date or '未提供'}
注册资本：{company.registered_capital or '未提供'}万元

【二、风险指标详情】

1. 裁判次数（近3年）
   - 近1年：{cai_1}次
   - 近2年：{cai_2}次
   - 近3年：{cai_3}次
   - 累计：{cai_total}次
   - 得分：{cai_score}分

2. 被执行次数（近3年）
   - 近1年：{zhi_1}次
   - 近2年：{zhi_2}次
   - 近3年：{zhi_3}次
   - 累计：{zhi_total}次
   - 得分：{zhi_score}分

3. 涉案金额（近3年）
   - 近1年：{s_an_1}万元
   - 近2年：{s_an_2}万元
   - 近3年：{s_an_3}万元
   - 累计：{s_an_total}万元
   - 得分：{s_an_score}分

4. 立案次数（近3年）
   - 近1年：{li_an_1}次
   - 近2年：{li_an_2}次
   - 近3年：{li_an_3}次
   - 累计：{li_an_total}次
   - 得分：{li_an_score}分

【三、风险评分计算】

评分公式：
总分 = 裁判得分×25% + 执行得分×30% + 涉案得分×25% + 立案得分×20%

计算过程：
总分 = {cai_score}×0.25 + {zhi_score}×0.30 + {s_an_score}×0.25 + {li_an_score}×0.20
     = {float(cai_score)*0.25:.2f} + {float(zhi_score)*0.30:.2f} + {float(s_an_score)*0.25:.2f} + {float(li_an_score)*0.20:.2f}
     = {risk_score}分

【四、风险评估结论】

综合风险得分：{risk_score}分（满分100分，分数越高风险越大）
风险等级：{risk_level_text}

风险等级说明：
- 0-30分：低风险（企业经营状况良好，风险可控）
- 30-60分：中风险（存在一定风险，需要关注）
- 60-100分：高风险（风险较大，需要谨慎对待）

【五、放贷建议】

{self._get_suggestion_text(risk_level, float(risk_score))}

【六、风险提示】

{self._get_risk_warnings(cai_total, zhi_total, s_an_total, li_an_total)}

═══════════════════════════════════════════════════════
报告生成时间：{self._get_current_time()}
评估依据：基于企业近3年的司法数据和经营数据
═══════════════════════════════════════════════════════
        """
    
    def _get_suggestion_text(self, risk_level, score):
        """获取放贷建议文本"""
        if risk_level == 'low' and score < 20:
            return """
建议：建议放贷
理由：企业风险评分很低，经营状况良好，司法风险可控。
建议授信额度：可根据企业注册资本和经营规模适当放宽。
建议贷款期限：1-3年
建议利率水平：基准利率或适当下浮
建议担保方式：信用贷款或简单担保即可
            """
        elif risk_level == 'high' or score >= 70:
            return """
建议：不建议放贷
理由：企业风险评分较高，存在较多司法纠纷，经营风险较大。
风险提示：建议暂缓放贷，或要求企业提供充分的风险缓释措施。
            """
        else:
            return """
建议：谨慎放贷
理由：企业存在一定风险，需要进一步审查和评估。
建议措施：
1. 进行详细的尽职调查
2. 要求提供充分的担保或抵押
3. 适当降低授信额度
4. 缩短贷款期限
5. 提高利率水平以覆盖风险
6. 加强贷后管理和监控
            """
    
    def _get_risk_warnings(self, cai_total, zhi_total, s_an_total, li_an_total):
        """获取风险警示"""
        warnings = []
        
        if cai_total > 5:
            warnings.append(f"⚠️ 近3年被裁判{cai_total}次，存在较多司法纠纷")
        
        if zhi_total > 3:
            warnings.append(f"⚠️ 近3年被执行{zhi_total}次，履约能力存疑")
        
        if s_an_total > 50000:
            warnings.append(f"⚠️ 近3年涉案金额达{s_an_total}万元，金额较大")
        
        if li_an_total > 10:
            warnings.append(f"⚠️ 近3年立案{li_an_total}次，诉讼风险较高")
        
        if not warnings:
            return "✓ 暂无重大风险警示"
        
        return "\n".join(warnings)
    
    def _get_current_time(self):
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')
    
    def generate_pdf_report(self, assessment):
        """生成 PDF 报告"""
        # TODO: 使用 reportlab 生成 PDF
        return f"/reports/{assessment.id}.pdf"
