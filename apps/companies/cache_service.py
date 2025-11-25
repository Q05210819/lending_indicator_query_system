"""
统计数据缓存服务
用于优化首页和统计大屏的数据加载速度
"""
from django.core.cache import cache
from django.db.models import Sum, Count
from decimal import Decimal
from .models import CompanyRatingBasis


class StatisticsCache:
    """统计数据缓存管理"""
    
    # 缓存键
    CACHE_KEY_STATISTICS = 'statistics:main'
    CACHE_KEY_RATING_BASIS = 'statistics:rating_basis'
    CACHE_KEY_RECENT_COMPANIES = 'statistics:recent_companies'
    
    # 缓存时间（秒）
    CACHE_TIMEOUT = 60 * 30  # 30分钟
    
    @classmethod
    def get_statistics(cls):
        """获取统计数据（带缓存）"""
        # 尝试从缓存获取
        try:
            cached_data = cache.get(cls.CACHE_KEY_STATISTICS)
            if cached_data:
                return cached_data
        except:
            pass  # Redis 不可用时跳过缓存
        
        # 缓存未命中，查询数据库
        data = cls._calculate_statistics()
        
        # 存入缓存
        try:
            cache.set(cls.CACHE_KEY_STATISTICS, data, cls.CACHE_TIMEOUT)
        except:
            pass  # Redis 不可用时跳过缓存
        
        return data
    
    @classmethod
    def get_rating_basis_list(cls, limit=100):
        """获取评级基础数据列表（带缓存）"""
        cache_key = f'{cls.CACHE_KEY_RATING_BASIS}:{limit}'
        
        # 尝试从缓存获取
        try:
            cached_data = cache.get(cache_key)
            if cached_data:
                return cached_data
        except:
            pass  # Redis 不可用时跳过缓存
        
        # 缓存未命中，查询数据库
        companies = CompanyRatingBasis.objects.all().order_by('-li_an_3')[:limit]
        
        data = []
        for company in companies:
            data.append({
                'id': company.id,
                'firm_id': company.firm_id or '',
                'name': company.name,
                'f_ren': company.f_ren,
                'li_an_1': company.li_an_1,
                'li_an_2': company.li_an_2,
                'li_an_3': company.li_an_3,
                'zhi_1': company.zhi_1,
                'zhi_2': company.zhi_2,
                'zhi_3': company.zhi_3,
                'zhuce_money': float(company.zhuce_money) if company.zhuce_money else 0
            })
        
        # 存入缓存
        try:
            cache.set(cache_key, data, cls.CACHE_TIMEOUT)
        except:
            pass  # Redis 不可用时跳过缓存
        
        return data
    
    @classmethod
    def get_recent_companies(cls, limit=10):
        """获取最近企业列表（带缓存）"""
        cache_key = f'{cls.CACHE_KEY_RECENT_COMPANIES}:{limit}'
        
        # 尝试从缓存获取
        try:
            cached_data = cache.get(cache_key)
            if cached_data:
                return cached_data
        except:
            pass  # Redis 不可用时跳过缓存
        
        # 缓存未命中，查询数据库
        recent_companies = CompanyRatingBasis.objects.order_by('-li_an_3', '-id')[:limit]
        
        data = []
        for idx, company in enumerate(recent_companies, 1):
            data.append({
                'id': company.id,
                'name': company.name,
                'year1': company.li_an_1,
                'year2': company.li_an_2,
                'year3': company.li_an_3,
            })
        
        # 存入缓存
        try:
            cache.set(cache_key, data, cls.CACHE_TIMEOUT)
        except:
            pass  # Redis 不可用时跳过缓存
        
        return data
    
    @classmethod
    def _calculate_statistics(cls):
        """计算统计数据"""
        # 企业总数
        total_companies = CompanyRatingBasis.objects.count()
        
        # 授信企业数（有立案记录的企业）
        credit_companies = CompanyRatingBasis.objects.filter(li_an_3__gt=0).count()
        
        # 实施企业数（有执行记录的企业）
        execution_companies = CompanyRatingBasis.objects.filter(zhi_3__gt=0).count()
        
        # 统计汇总数据
        rating_stats = CompanyRatingBasis.objects.aggregate(
            total_judgment_1y=Sum('cai_1'),
            total_judgment_2y=Sum('cai_2'),
            total_judgment_3y=Sum('cai_3'),
            total_case_1y=Sum('s_an_1'),
            total_case_2y=Sum('s_an_2'),
            total_case_3y=Sum('s_an_3'),
            total_filing_1y=Sum('li_an_1'),
            total_filing_2y=Sum('li_an_2'),
            total_filing_3y=Sum('li_an_3'),
            total_execution_1y=Sum('zhi_1'),
            total_execution_2y=Sum('zhi_2'),
            total_execution_3y=Sum('zhi_3'),
            total_registered_capital=Sum('zhuce_money')
        )
        
        return {
            'total_companies': total_companies,
            'credit_companies': credit_companies,
            'execution_companies': execution_companies,
            'total_registered_capital': float(rating_stats['total_registered_capital'] or 0),
            # 近1年数据
            'total_judgment_1y': rating_stats['total_judgment_1y'] or 0,
            'total_case_1y': rating_stats['total_case_1y'] or 0,
            'total_filing_1y': rating_stats['total_filing_1y'] or 0,
            'total_execution_1y': rating_stats['total_execution_1y'] or 0,
            # 近2年数据
            'total_judgment_2y': rating_stats['total_judgment_2y'] or 0,
            'total_case_2y': rating_stats['total_case_2y'] or 0,
            'total_filing_2y': rating_stats['total_filing_2y'] or 0,
            'total_execution_2y': rating_stats['total_execution_2y'] or 0,
            # 近3年数据
            'total_judgment_3y': rating_stats['total_judgment_3y'] or 0,
            'total_case_3y': rating_stats['total_case_3y'] or 0,
            'total_filing_3y': rating_stats['total_filing_3y'] or 0,
            'total_execution_3y': rating_stats['total_execution_3y'] or 0,
        }
    
    @classmethod
    def refresh_all_cache(cls):
        """刷新所有缓存"""
        # 刷新统计数据
        data = cls._calculate_statistics()
        cache.set(cls.CACHE_KEY_STATISTICS, data, cls.CACHE_TIMEOUT)
        
        # 刷新评级基础数据
        cls.get_rating_basis_list(100)
        
        # 刷新最近企业
        cls.get_recent_companies(10)
        
        return {
            'status': 'success',
            'message': '缓存刷新成功',
            'cached_keys': [
                cls.CACHE_KEY_STATISTICS,
                cls.CACHE_KEY_RATING_BASIS,
                cls.CACHE_KEY_RECENT_COMPANIES
            ]
        }
    
    @classmethod
    def clear_cache(cls):
        """清除所有缓存"""
        try:
            cache.delete(cls.CACHE_KEY_STATISTICS)
            cache.delete(f'{cls.CACHE_KEY_RATING_BASIS}:100')
            cache.delete(f'{cls.CACHE_KEY_RECENT_COMPANIES}:10')
            return {'status': 'success', 'message': '缓存清除成功'}
        except:
            return {'status': 'warning', 'message': 'Redis 不可用，跳过缓存清除'}
