"""
企业评级基础数据导入命令
使用方法: python manage.py import_rating_data <csv_file_path>
"""
import csv
from decimal import Decimal, InvalidOperation
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.companies.models import CompanyRatingBasis


class Command(BaseCommand):
    help = '从 CSV 文件导入企业评级基础数据'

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
        
        self.stdout.write(self.style.SUCCESS(f'开始导入评级数据: {csv_file}'))
        
        try:
            with open(csv_file, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                
                records_to_create = []
                success_count = 0
                error_count = 0
                update_count = 0
                
                for row in reader:
                    try:
                        # 解析数据
                        data = self._parse_rating_data(row)
                        
                        # 检查是否已存在
                        company_id = data['company_id']
                        existing = CompanyRatingBasis.objects.filter(company_id=company_id).first()
                        
                        if existing:
                            # 更新现有记录
                            for key, value in data.items():
                                setattr(existing, key, value)
                            existing.save()
                            update_count += 1
                            self.stdout.write(
                                self.style.WARNING(f"更新: {data['name']}")
                            )
                        else:
                            # 创建新记录
                            record = CompanyRatingBasis(**data)
                            records_to_create.append(record)
                            
                            # 批量插入
                            if len(records_to_create) >= batch_size:
                                self._bulk_create(records_to_create)
                                success_count += len(records_to_create)
                                self.stdout.write(
                                    self.style.SUCCESS(f'已导入 {success_count} 条数据')
                                )
                                records_to_create = []
                    
                    except Exception as e:
                        error_count += 1
                        self.stdout.write(
                            self.style.ERROR(f"导入失败: {row.get('name', 'Unknown')} - {str(e)}")
                        )
                        continue
                
                # 插入剩余数据
                if records_to_create:
                    self._bulk_create(records_to_create)
                    success_count += len(records_to_create)
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\n导入完成！\n新增: {success_count} 条\n更新: {update_count} 条\n失败: {error_count} 条'
                    )
                )
        
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'文件不存在: {csv_file}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'导入失败: {str(e)}'))

    def _parse_rating_data(self, row):
        """解析 CSV 行数据"""
        
        # 解析整数
        def parse_int(value_str):
            if not value_str or value_str.strip() == '':
                return 0
            try:
                return int(float(value_str))
            except:
                return 0
        
        # 解析金额
        def parse_decimal(value_str):
            if not value_str or value_str.strip() == '':
                return None
            try:
                # 移除所有非数字字符（除了小数点和负号）
                cleaned = ''.join(c for c in str(value_str) if c.isdigit() or c in '.-')
                return Decimal(cleaned) if cleaned else None
            except (InvalidOperation, ValueError):
                return None
        
        return {
            'company_id': row.get('id', '').strip(),
            'name': row.get('name', '').strip(),
            
            # 裁判次数
            'cai_1': parse_int(row.get('cai_1')),
            'cai_2': parse_int(row.get('cai_2')),
            'cai_3': parse_int(row.get('cai_3')),
            
            # 涉案数量
            's_an_1': parse_int(row.get('s_an_1')),
            's_an_2': parse_int(row.get('s_an_2')),
            's_an_3': parse_int(row.get('s_an_3')),
            
            # 立案次数
            'li_an_1': parse_int(row.get('li_an_1')),
            'li_an_2': parse_int(row.get('li_an_2')),
            'li_an_3': parse_int(row.get('li_an_3')),
            
            # 执行次数
            'zhi_1': parse_int(row.get('zhi_1')),
            'zhi_2': parse_int(row.get('zhi_2')),
            'zhi_3': parse_int(row.get('zhi_3')),
            
            # 企业基本信息
            'f_ren': row.get('f_ren', '').strip(),
            'zhuce_money': parse_decimal(row.get('zhuce_money')),
            'jing_fan': row.get('jing_fan', '').strip(),
            'qiye_type': row.get('qiye_type', '').strip(),
            
            # 数据行标识
            'id_num': parse_int(row.get('id_num')),
        }

    @transaction.atomic
    def _bulk_create(self, records):
        """批量创建记录"""
        if records:
            CompanyRatingBasis.objects.bulk_create(records, ignore_conflicts=True)
