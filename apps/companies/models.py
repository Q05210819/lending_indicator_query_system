from django.db import models


class Company(models.Model):
    """企业基本信息 - 完整字段版本"""
    
    # 基础标识信息
    firm_id = models.CharField('企业ID', max_length=100, blank=True)
    firm_eid = models.CharField('企业EID', max_length=100, blank=True)
    
    # 企业基本信息
    name = models.CharField('企业名称', max_length=255, db_index=True)
    firm_name_sh = models.CharField('企业简称', max_length=255, blank=True)
    firm_name_en = models.CharField('企业英文名称', max_length=255, blank=True)
    
    # 统一代码信息
    credit_code = models.CharField('统一社会信用代码', max_length=50, unique=True, db_index=True)
    reg_no = models.CharField('注册号', max_length=50, blank=True)
    org_no = models.CharField('组织机构代码', max_length=50, blank=True)
    tax_no = models.CharField('税务编号', max_length=50, blank=True)
    
    # 企业分类
    firm_category = models.CharField('企业类别', max_length=10, blank=True, help_text='E=企业, P=个体户')
    firm_type = models.CharField('企业类型', max_length=100, blank=True)
    firm_type_code = models.CharField('企业类型编码', max_length=50, blank=True)
    firm_org_type = models.CharField('企业组织类型', max_length=50, blank=True)
    firm_properties = models.CharField('企业性质', max_length=50, blank=True)
    firm_scale = models.CharField('企业规模', max_length=50, blank=True)
    
    # 经营状态
    ope_status = models.CharField('经营状态', max_length=10, blank=True, help_text='1=在营, 2=注销')
    status = models.CharField('企业状态', max_length=50, default='在营')
    
    # 法定代表人信息
    legal_person = models.CharField('法定代表人', max_length=100, blank=True, db_index=True)
    legal_rep_id = models.CharField('法定代表人ID', max_length=100, blank=True)
    legal_rep_type = models.CharField('法定代表人类型', max_length=50, blank=True)
    legal_rep_category = models.CharField('法定代表人类别', max_length=50, blank=True)
    
    # 注册资本
    registered_capital = models.DecimalField('注册资本', max_digits=20, decimal_places=6, null=True, blank=True)
    reg_cap_cur = models.CharField('注册资本币种', max_length=10, default='CNY')
    rec_cap = models.DecimalField('实收资本', max_digits=20, decimal_places=6, null=True, blank=True)
    
    # 日期信息
    establishment_date = models.DateField('成立日期', null=True, blank=True, db_index=True)
    open_date = models.DateField('开业日期', null=True, blank=True)
    close_date = models.DateField('营业结束日期', null=True, blank=True)
    cancel_date = models.DateField('注销日期', null=True, blank=True)
    cancel_reason = models.TextField('注销原因', blank=True)
    rev_date = models.DateField('吊销日期', null=True, blank=True)
    rev_certificates = models.CharField('吊销凭证', max_length=255, blank=True)
    appr_date = models.DateField('核准日期', null=True, blank=True)
    ope_period = models.CharField('营业期限', max_length=100, blank=True)
    
    # 登记机关
    reg_agency = models.CharField('登记机关', max_length=255, blank=True)
    reg_agency_area_code = models.CharField('登记机关区域代码', max_length=20, blank=True)
    
    # 地理位置信息
    province = models.CharField('省份', max_length=50, blank=True)
    city = models.CharField('城市', max_length=50, blank=True, db_index=True)
    district = models.CharField('区县', max_length=50, blank=True, db_index=True)
    usc_code_area_code = models.CharField('信用代码区域代码', max_length=20, blank=True)
    ope_addr_code = models.CharField('经营地址代码', max_length=20, blank=True)
    reg_addr_code = models.CharField('注册地址代码', max_length=20, blank=True)
    
    # 地址信息
    ope_address = models.CharField('经营地址', max_length=500, blank=True)
    reg_address = models.CharField('注册地址', max_length=500, blank=True)
    address = models.CharField('详细地址', max_length=500, blank=True)
    
    # 坐标信息
    bd_longitude = models.DecimalField('百度经度', max_digits=12, decimal_places=8, null=True, blank=True)
    bd_latitude = models.DecimalField('百度纬度', max_digits=12, decimal_places=8, null=True, blank=True)
    gd_longitude = models.DecimalField('高德经度', max_digits=12, decimal_places=8, null=True, blank=True)
    gd_latitude = models.DecimalField('高德纬度', max_digits=12, decimal_places=8, null=True, blank=True)
    longitude = models.DecimalField('经度', max_digits=12, decimal_places=8, null=True, blank=True)
    latitude = models.DecimalField('纬度', max_digits=12, decimal_places=8, null=True, blank=True)
    
    # 行业信息
    ind_econ_code = models.CharField('行业经济代码', max_length=50, blank=True)
    ind_econ_name = models.CharField('行业经济名称', max_length=255, blank=True)
    
    # 经营范围
    business_scope = models.TextField('经营范围', blank=True)
    ope_scope = models.TextField('经营范围详情', blank=True)
    
    # 人员信息
    emp_num = models.CharField('员工人数', max_length=50, blank=True)
    insured_emp_num = models.IntegerField('参保人数', null=True, blank=True)
    
    # 上级机构
    parent_name = models.CharField('上级机构名称', max_length=255, blank=True)
    parent_type = models.IntegerField('上级机构类型', null=True, blank=True)
    
    # 企业简介和标识
    profile = models.TextField('企业简介', blank=True)
    logo_url = models.CharField('企业Logo地址', max_length=500, blank=True)
    firm_name_used = models.TextField('曾用名', blank=True, help_text='JSON格式存储')
    
    # 系统字段
    is_history = models.IntegerField('是否历史记录', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'company_info'
        verbose_name = '企业信息'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['credit_code']),
            models.Index(fields=['legal_person']),
            models.Index(fields=['city', 'district']),
            models.Index(fields=['establishment_date']),
        ]
    
    def __str__(self):
        return self.name


class CaseInfo(models.Model):
    """立案信息"""
    ROLE_CHOICES = (
        ('plaintiff', '原告'),
        ('defendant', '被告'),
        ('third_party', '第三人'),
    )
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='cases')
    case_number = models.CharField('案号', max_length=100)
    case_date = models.DateField('立案日期')
    case_reason = models.CharField('案由', max_length=255)
    court = models.CharField('法院', max_length=255)
    role = models.CharField('涉案角色', max_length=20, choices=ROLE_CHOICES)
    amount = models.DecimalField('涉案金额(元)', max_digits=15, decimal_places=2, null=True, blank=True)
    case_status = models.CharField('案件状态', max_length=50, default='审理中')
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'case_info'
        verbose_name = '立案信息'
        verbose_name_plural = verbose_name
        ordering = ['-case_date']
    
    def __str__(self):
        return f"{self.company.name} - {self.case_number}"


class RiskIndicator(models.Model):
    """风险指标"""
    company = models.OneToOneField(Company, on_delete=models.CASCADE, related_name='risk_indicator')
    
    # 近1年指标
    case_count_1y = models.IntegerField('近1年立案次数', default=0)
    case_amount_1y = models.DecimalField('近1年涉案金额', max_digits=15, decimal_places=2, default=0)
    execution_count_1y = models.IntegerField('近1年被执行次数', default=0)
    judgment_count_1y = models.IntegerField('近1年裁判次数', default=0)
    
    # 近2年指标
    case_count_2y = models.IntegerField('近2年立案次数', default=0)
    case_amount_2y = models.DecimalField('近2年涉案金额', max_digits=15, decimal_places=2, default=0)
    execution_count_2y = models.IntegerField('近2年被执行次数', default=0)
    judgment_count_2y = models.IntegerField('近2年裁判次数', default=0)
    
    # 近3年指标
    case_count_3y = models.IntegerField('近3年立案次数', default=0)
    case_amount_3y = models.DecimalField('近3年涉案金额', max_digits=15, decimal_places=2, default=0)
    execution_count_3y = models.IntegerField('近3年被执行次数', default=0)
    judgment_count_3y = models.IntegerField('近3年裁判次数', default=0)
    
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'risk_indicator'
        verbose_name = '风险指标'
        verbose_name_plural = verbose_name



class CompanyRatingBasis(models.Model):
    """企业评级基础数据 - 完整字段版本"""
    
    # 基础标识
    name = models.CharField('企业名称', max_length=255, db_index=True)
    
    # 风险指标 - 裁判次数（近1-3年）
    cai_1 = models.IntegerField('近1年被裁判次数', default=0)
    cai_2 = models.IntegerField('近2年被裁判次数', default=0)
    cai_3 = models.IntegerField('近3年被裁判次数', default=0)
    
    # 风险指标 - 涉案数量（近1-3年）
    s_an_1 = models.IntegerField('近1年涉案数量', default=0)
    s_an_2 = models.IntegerField('近2年涉案数量', default=0)
    s_an_3 = models.IntegerField('近3年涉案数量', default=0)
    
    # 风险指标 - 立案次数（近1-3年）
    li_an_1 = models.IntegerField('近1年立案次数', default=0)
    li_an_2 = models.IntegerField('近2年立案次数', default=0)
    li_an_3 = models.IntegerField('近3年立案次数', default=0)
    
    # 风险指标 - 执行次数（近1-3年）
    zhi_1 = models.IntegerField('近1年被执行次数', default=0)
    zhi_2 = models.IntegerField('近2年被执行次数', default=0)
    zhi_3 = models.IntegerField('近3年被执行次数', default=0)
    
    # 企业基本信息
    f_ren = models.CharField('法定代表人', max_length=100, blank=True, db_index=True)
    zhuce_money = models.DecimalField('注册资本', max_digits=20, decimal_places=2, null=True, blank=True)
    jing_fan = models.TextField('经营范围', blank=True)
    qiye_type = models.CharField('企业类型', max_length=100, blank=True)
    
    # CSV 文件中的其他字段
    id_num_x = models.CharField('ID编号X', max_length=100, blank=True)
    firm_eid = models.CharField('企业EID', max_length=100, blank=True)
    firm_id = models.CharField('企业ID', max_length=100, blank=True, db_index=True)
    firm_name = models.CharField('企业全称', max_length=255, blank=True)
    usc_code = models.CharField('统一社会信用代码', max_length=100, blank=True, db_index=True)
    reg_no = models.CharField('注册号', max_length=100, blank=True)
    org_no = models.CharField('组织机构代码', max_length=100, blank=True)
    tax_no = models.CharField('税务登记号', max_length=100, blank=True)
    firm_name_sh = models.CharField('企业简称', max_length=255, blank=True)
    firm_name_en = models.CharField('企业英文名', max_length=255, blank=True)
    firm_category = models.CharField('企业类别', max_length=50, blank=True)
    ope_status = models.IntegerField('经营状态', null=True, blank=True)
    legal_rep = models.CharField('法定代表人', max_length=100, blank=True)
    legal_rep_id = models.CharField('法定代表人ID', max_length=100, blank=True)
    legal_rep_type = models.CharField('法定代表人类型', max_length=50, blank=True)
    legal_rep_category = models.CharField('法定代表人类别', max_length=50, blank=True)
    firm_type = models.DecimalField('企业类型代码', max_digits=10, decimal_places=2, null=True, blank=True)
    firm_type_code = models.IntegerField('企业类型编码', null=True, blank=True)
    firm_org_type = models.IntegerField('企业组织类型', null=True, blank=True)
    firm_properties = models.IntegerField('企业性质', null=True, blank=True)
    est_date = models.DateField('成立日期', null=True, blank=True)
    cancel_date = models.DateField('注销日期', null=True, blank=True)
    cancel_reason = models.TextField('注销原因', blank=True)
    rev_date = models.DateField('吊销日期', null=True, blank=True)
    rev_certificates = models.TextField('吊销证书', blank=True)
    reg_agency = models.CharField('登记机关', max_length=255, blank=True)
    reg_agency_area_code = models.DecimalField('登记机关区域代码', max_digits=10, decimal_places=2, null=True, blank=True)
    usc_code_area_code = models.DecimalField('信用代码区域代码', max_digits=10, decimal_places=2, null=True, blank=True)
    ind_econ_code = models.CharField('行业经济代码', max_length=50, blank=True)
    ind_econ_name = models.CharField('行业经济名称', max_length=255, blank=True)
    appr_date = models.DateField('核准日期', null=True, blank=True)
    emp_num = models.IntegerField('员工数量', null=True, blank=True)
    insured_emp_num = models.IntegerField('参保员工数量', null=True, blank=True)
    ope_address = models.TextField('经营地址', blank=True)
    reg_address = models.TextField('注册地址', blank=True)
    ope_addr_code = models.CharField('经营地址代码', max_length=50, blank=True)
    reg_addr_code = models.CharField('注册地址代码', max_length=50, blank=True)
    open_date = models.DateField('开业日期', null=True, blank=True)
    close_date = models.DateField('关闭日期', null=True, blank=True)
    ope_period = models.CharField('经营期限', max_length=100, blank=True)
    province = models.DecimalField('省份代码', max_digits=10, decimal_places=2, null=True, blank=True)
    city = models.DecimalField('城市代码', max_digits=10, decimal_places=2, null=True, blank=True)
    district = models.DecimalField('区县代码', max_digits=10, decimal_places=2, null=True, blank=True)
    bd_longitude = models.DecimalField('百度经度', max_digits=12, decimal_places=8, null=True, blank=True)
    bd_latitude = models.DecimalField('百度纬度', max_digits=12, decimal_places=8, null=True, blank=True)
    gd_longitude = models.DecimalField('高德经度', max_digits=12, decimal_places=8, null=True, blank=True)
    gd_latitude = models.DecimalField('高德纬度', max_digits=12, decimal_places=8, null=True, blank=True)
    reg_cap = models.DecimalField('注册资本', max_digits=20, decimal_places=2, null=True, blank=True)
    reg_cap_cur = models.CharField('注册资本币种', max_length=10, blank=True)
    rec_cap = models.DecimalField('实收资本', max_digits=20, decimal_places=2, null=True, blank=True)
    ope_scope = models.TextField('经营范围详情', blank=True)
    firm_scale = models.CharField('企业规模', max_length=50, blank=True)
    parent_name = models.CharField('母公司名称', max_length=255, blank=True)
    parent_type = models.CharField('母公司类型', max_length=50, blank=True)
    profile = models.TextField('企业简介', blank=True)
    firm_name_used = models.TextField('曾用名', blank=True)
    logo_url = models.TextField('Logo URL', blank=True)
    is_history = models.IntegerField('是否历史数据', null=True, blank=True)
    id_num_y = models.CharField('ID编号Y', max_length=100, blank=True)
    
    # 系统字段
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'company_rating_basis'
        verbose_name = '企业评级基础数据'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['usc_code']),
            models.Index(fields=['firm_id']),
            models.Index(fields=['f_ren']),
        ]
    
    def __str__(self):
        return self.name
