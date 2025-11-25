"""
AI分析服务
使用智谱 GLM-4 API
"""
import requests
import json
from datetime import datetime


class ZhipuAIService:
    """智谱AI服务"""
    
    def __init__(self):
        self.api_key = "89a7f9b180724aaf96b016048b1890fe.eaUwg0kDpsvZ5NM1"
        self.api_url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    
    def analyze_lending_risk(self, company_data):
        """
        分析企业放贷风险
        
        Args:
            company_data: 企业信息字典
        
        Returns:
            AI分析结果
        """
        # 构建提示词
        prompt = self._build_lending_analysis_prompt(company_data)
        
        # 调用智谱API
        response = self._call_api(prompt)
        
        return response
    
    def _build_lending_analysis_prompt(self, data):
        """构建放贷分析提示词"""
        
        # 计算企业年龄
        company_age = "未知"
        if data.get('establishment_date'):
            try:
                est_date = datetime.strptime(str(data['establishment_date']), '%Y-%m-%d')
                years = (datetime.now() - est_date).days / 365
                company_age = f"{years:.1f}年"
            except:
                pass
        
        # 计算风险评分（根据新的评估逻辑）
        cai_total = (data.get('cai_1', 0) or 0) + (data.get('cai_2', 0) or 0) + (data.get('cai_3', 0) or 0)
        zhi_total = (data.get('zhi_1', 0) or 0) + (data.get('zhi_2', 0) or 0) + (data.get('zhi_3', 0) or 0)
        s_an_total = (data.get('s_an_1', 0) or 0) + (data.get('s_an_2', 0) or 0) + (data.get('s_an_3', 0) or 0)
        li_an_total = (data.get('li_an_1', 0) or 0) + (data.get('li_an_2', 0) or 0) + (data.get('li_an_3', 0) or 0)
        
        # 各维度得分计算
        cai_score = min(cai_total * 5, 100)  # 裁判次数得分
        zhi_score = min(zhi_total * 10, 100)  # 被执行次数得分
        s_an_score = min(s_an_total / 10000, 100)  # 涉案金额得分（万元单位转换）
        li_an_score = min(li_an_total * 5, 100)  # 立案次数得分
        
        # 加权计算总分
        total_score = (
            cai_score * 0.25 +  # 裁判次数权重25%
            zhi_score * 0.3 +   # 被执行次数权重30%
            s_an_score * 0.25 + # 涉案金额权重25%
            li_an_score * 0.2   # 立案次数权重20%
        )
        
        prompt = f"""你是一位专业的企业风险评估和信贷审批专家，请根据以下企业信息进行全面的风险分析，并给出是否放贷的专业建议。

【企业基本信息】
- 企业名称：{data.get('company_name', '未提供')}
- 注册资本：{data.get('registered_capital', '未提供')}万元
- 成立时间：{data.get('establishment_date', '未提供')}（企业年龄：{company_age}）
- 经营范围：{data.get('business_scope', '未提供')}

【风险指标数据（近3年累计）】
- 裁判次数：近1年 {data.get('cai_1', 0)}次，近2年 {data.get('cai_2', 0)}次，近3年 {data.get('cai_3', 0)}次（累计：{cai_total}次）
- 执行次数：近1年 {data.get('zhi_1', 0)}次，近2年 {data.get('zhi_2', 0)}次，近3年 {data.get('zhi_3', 0)}次（累计：{zhi_total}次）
- 涉案金额：近1年 {data.get('s_an_1', 0)}万元，近2年 {data.get('s_an_2', 0)}万元，近3年 {data.get('s_an_3', 0)}万元（累计：{s_an_total}万元）
- 立案次数：近1年 {data.get('li_an_1', 0)}次，近2年 {data.get('li_an_2', 0)}次，近3年 {data.get('li_an_3', 0)}次（累计：{li_an_total}次）

【风险评分计算】
- 裁判次数得分：{cai_score:.2f}分（权重25%）
- 执行次数得分：{zhi_score:.2f}分（权重30%）
- 涉案金额得分：{s_an_score:.2f}分（权重25%）
- 立案次数得分：{li_an_score:.2f}分（权重20%）
- 综合风险评分：{total_score:.2f}分（满分100分，分数越高风险越大）

请按照以下结构进行专业分析：

【一、综合风险评级】
根据综合风险评分（{total_score:.2f}分），给出明确的风险等级：
- 0-30分：低风险
- 30-60分：中风险
- 60-100分：高风险

【二、风险因素分析】
1. 诉讼风险分析（裁判次数和立案次数）
2. 执行风险分析（被执行次数）
3. 资金风险分析（涉案金额）
4. 经营风险分析（结合企业年龄和注册资本）

【三、关键风险点】
列出3-5个最需要关注的风险点

【四、放贷建议】
明确给出：建议放贷 / 谨慎放贷 / 不建议放贷

【五、具体建议】
如果建议放贷或谨慎放贷，请给出：
1. 建议授信额度范围
2. 建议贷款期限
3. 建议利率水平
4. 建议担保方式
5. 风险缓释措施

【六、注意事项】
列出需要特别关注的事项和建议进行的尽职调查内容

请以专业、客观、严谨的态度进行分析，确保建议具有实际操作价值。"""
        
        return prompt
    
    def _call_api(self, prompt):
        """调用智谱API"""
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "glm-4",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "top_p": 0.9,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                return {
                    'success': True,
                    'content': content,
                    'usage': result.get('usage', {})
                }
            else:
                return {
                    'success': False,
                    'error': f"API调用失败: {response.status_code}",
                    'detail': response.text
                }
        
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'error': 'API调用超时，请稍后重试'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'API调用异常: {str(e)}'
            }
    
    def extract_risk_info(self, ai_response):
        """从AI响应中提取关键信息"""
        content = ai_response.get('content', '')
        
        # 提取风险等级
        risk_level = '未知'
        if '低风险' in content:
            risk_level = '低风险'
        elif '中风险' in content:
            risk_level = '中风险'
        elif '高风险' in content:
            risk_level = '高风险'
        
        # 提取放贷建议
        lending_suggestion = '未知'
        if '建议放贷' in content and '不建议放贷' not in content:
            lending_suggestion = '建议放贷'
        elif '谨慎放贷' in content:
            lending_suggestion = '谨慎放贷'
        elif '不建议放贷' in content:
            lending_suggestion = '不建议放贷'
        
        return {
            'risk_level': risk_level,
            'lending_suggestion': lending_suggestion
        }
