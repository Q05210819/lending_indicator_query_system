"""
企业数据导入命令
使用方法: python manage.py import_companies <csv_file_path>
"""
import csv
from decimal import Decimal, InvalidOperation
from datetime import datetime
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.companies.models import Company, RiskIndicator


class Command(BaseCommand):
    help = '从 CSV 文件导入企业数据'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='CSV 文件路径')
        parser.add_argument(
            '--batch-size',
            type=int,
            default=1000,
            help='批量插入的数量（默认 1000）'
        )

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        batch_size = options['batch_size']
        
        self.stdout.write(self.style.SUCCESS(f'开始导入数据: {csv_file}'))
        
        try:
            with open(csv_file, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                
                companies_to_create = []
                indicators_to_create = []
                success_count = 0
                error_count = 0
                
                for row in reader:
                    try:
                        # 解析企业数据
                        company_data = self._parse_company_data(row)
                        
                        # 检查是否已存在
                        if Company.objects.filter(credit_code=company_data['credit_code']).exists():
                            self.stdout.write(
                                self.style.WARNING(f"企业已存在，跳过: {company_data['name']}")
                            )
                            continue
                        
                        company = Company(**company_data)
                        companies_to_create.append(company)
                        
                        # 批量插入
                        if len(companies_to_create) >= batch_size:
                            self._bulk_create(companies_to_create, indicators_to_create)
                            success_count += len(companies_to_create)
                            self.stdout.write(
                                self.style.SUCCESS(f'已导入 {success_count} 条数据')
                            )
                            companies_to_create = []
                            indicators_to_create = []
                    
                    except Exception as e:
                        error_count += 1
                        self.stdout.write(
                            self.style.ERROR(f"导入失败: {row.get('firm_name', 'Unknown')} - {str(e)}")
                        )
                        continue
                
                # 插入剩余数据
                if companies_to_create:
                    self._bulk_create(companies_to_create, indicators_to_create)
                    success_count += len(companies_to_create)
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\n导入完成！\n成功: {success_count} 条\n失败: {error_count} 条'
                    )
                )
        
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'文件不存在: {csv_file}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'导入失败: {str(e)}'))

    def _parse_company_data(self, row):
        """解析 CSV 行数据为企业模型数据 - 完整字段版本"""
        
        # 解析日期
        def parse_date(date_str):
            if not date_str or date_str.strip() == '':
                return None
            try:
                return datetime.strptime(date_str.strip(), '%Y-%m-%d').date()
            except:
                return None
        
        # 解析金额
        def parse_decimal(value_str, max_digits=20):
            if not value_str or value_str.strip() == '':
                return None
            try:
                # 移除所有非数字字符（除了小数点和负号）
                cleaned = ''.join(c for c in str(value_str) if c.isdigit() or c in '.-')
                return Decimal(cleaned) if cleaned else None
            except (InvalidOperation, ValueError):
                return None
        
        # 解析整数
        def parse_int(value_str):
            if not value_str or value_str.strip() == '':
                return None
            try:
                return int(float(value_str))
            except:
                return None
        
        # 解析经营状态
        ope_status = row.get('ope_status', '1')
        status_map = {'1': '在营', '2': '注销'}
        status = status_map.get(ope_status, '在营')
        
        # 提取省市区信息
        province_code = row.get('province', '')
        city_code = row.get('city', '')
        district_code = row.get('district', '')
        
        # 区域映射
        province = '重庆市' if province_code.startswith('500') else ''
        city = '重庆市' if city_code.startswith('5001') else ''
        district_map = {
            '500105': '江北区', '500106': '沙坪坝区', '500107': '九龙坡区',
            '500108': '南岸区', '500109': '北碚区', '500110': '綦江区',
            '500111': '大足区', '500112': '渝北区', '500113': '巴南区',
            '500114': '黔江区', '500115': '长寿区', '500116': '江津区',
            '500117': '合川区', '500118': '永川区', '500119': '南川区',
            '500120': '璧山区', '500151': '铜梁区', '500152': '潼南区',
            '500153': '荣昌区', '500154': '开州区', '500155': '梁平区',
            '500156': '武隆区',
        }
        district = district_map.get(district_code, '')
        
        # 获取地址（优先使用注册地址）
        address = row.get('reg_address', '').strip() or row.get('ope_address', '').strip()
        
        return {
            # 基础标识
            'firm_id': row.get('firm_id', '').strip(),
            'firm_eid': row.get('firm_eid', '').strip(),
            
            # 企业名称
            'name': row.get('firm_name', '').strip(),
            'firm_name_sh': row.get('firm_name_sh', '').strip(),
            'firm_name_en': row.get('firm_name_en', '').strip(),
            
            # 统一代码
            'credit_code': row.get('usc_code', '').strip(),
            'reg_no': row.get('reg_no', '').strip(),
            'org_no': row.get('org_no', '').strip(),
            'tax_no': row.get('tax_no', '').strip(),
            
            # 企业分类
            'firm_category': row.get('firm_category', '').strip(),
            'firm_type': row.get('firm_type', '').strip(),
            'firm_type_code': row.get('firm_type_code', '').strip(),
            'firm_org_type': row.get('firm_org_type', '').strip(),
            'firm_properties': row.get('firm_properties', '').strip(),
            'firm_scale': row.get('firm_scale', '').strip(),
            
            # 经营状态
            'ope_status': ope_status,
            'status': status,
            
            # 法定代表人
            'legal_person': row.get('legal_rep', '').strip(),
            'legal_rep_id': row.get('legal_rep_id', '').strip(),
            'legal_rep_type': row.get('legal_rep_type', '').strip(),
            'legal_rep_category': row.get('legal_rep_category', '').strip(),
            
            # 注册资本
            'registered_capital': parse_decimal(row.get('reg_cap')),
            'reg_cap_cur': row.get('reg_cap_cur', '').strip() or 'CNY',
            'rec_cap': parse_decimal(row.get('rec_cap')),
            
            # 日期信息
            'establishment_date': parse_date(row.get('est_date')),
            'open_date': parse_date(row.get('open_date')),
            'close_date': parse_date(row.get('close_date')),
            'cancel_date': parse_date(row.get('cancel_date')),
            'cancel_reason': row.get('cancel_reason', '').strip(),
            'rev_date': parse_date(row.get('rev_date')),
            'rev_certificates': row.get('rev_certificates', '').strip(),
            'appr_date': parse_date(row.get('appr_date')),
            'ope_period': row.get('ope_period', '').strip(),
            
            # 登记机关
            'reg_agency': row.get('reg_agency', '').strip(),
            'reg_agency_area_code': row.get('reg_agency_area_code', '').strip(),
            
            # 地理位置
            'province': province,
            'city': city,
            'district': district,
            'usc_code_area_code': row.get('usc_code_area_code', '').strip(),
            'ope_addr_code': row.get('ope_addr_code', '').strip(),
            'reg_addr_code': row.get('reg_addr_code', '').strip(),
            
            # 地址
            'ope_address': row.get('ope_address', '').strip(),
            'reg_address': row.get('reg_address', '').strip(),
            'address': address,
            
            # 坐标
            'bd_longitude': parse_decimal(row.get('bd_longitude')),
            'bd_latitude': parse_decimal(row.get('bd_latitude')),
            'gd_longitude': parse_decimal(row.get('gd_longitude')),
            'gd_latitude': parse_decimal(row.get('gd_latitude')),
            'longitude': parse_decimal(row.get('gd_longitude')),  # 默认使用高德坐标
            'latitude': parse_decimal(row.get('gd_latitude')),
            
            # 行业信息
            'ind_econ_code': row.get('ind_econ_code', '').strip(),
            'ind_econ_name': row.get('ind_econ_name', '').strip(),
            
            # 经营范围
            'business_scope': row.get('ope_scope', '').strip(),
            'ope_scope': row.get('ope_scope', '').strip(),
            
            # 人员信息
            'emp_num': row.get('emp_num', '').strip(),
            'insured_emp_num': parse_int(row.get('insured_emp_num')),
            
            # 上级机构
            'parent_name': row.get('parent_name', '').strip(),
            'parent_type': parse_int(row.get('parent_type')),
            
            # 企业简介
            'profile': row.get('profile', '').strip(),
            'logo_url': row.get('logo_url', '').strip(),
            'firm_name_used': row.get('firm_name_used', '').strip(),
            
            # 系统字段
            'is_history': parse_int(row.get('is_history')) or 0,
        }

    @transaction.atomic
    def _bulk_create(self, companies, indicators):
        """批量创建企业和风险指标"""
        if companies:
            Company.objects.bulk_create(companies, ignore_conflicts=True)
            
            # 为每个企业创建默认的风险指标
            created_companies = Company.objects.filter(
                credit_code__in=[c.credit_code for c in companies]
            )
            
            risk_indicators = [
                RiskIndicator(company=company)
                for company in created_companies
                if not hasattr(company, 'risk_indicator')
            ]
            
            if risk_indicators:
                RiskIndicator.objects.bulk_create(risk_indicators, ignore_conflicts=True)
