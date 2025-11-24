"""
Celery 定时任务
用于定时刷新统计数据缓存
"""
from celery import shared_task
from .cache_service import StatisticsCache


@shared_task
def refresh_statistics_cache():
    """
    定时刷新统计数据缓存
    建议每15-30分钟执行一次
    """
    try:
        result = StatisticsCache.refresh_all_cache()
        return {
            'status': 'success',
            'message': '统计缓存刷新成功',
            'result': result
        }
    except Exception as e:
        return {
            'status': 'error',
            'message': f'统计缓存刷新失败: {str(e)}'
        }


@shared_task
def warm_up_cache():
    """
    预热缓存
    在系统启动或低峰期执行
    """
    try:
        # 预加载统计数据
        StatisticsCache.get_statistics()
        
        # 预加载评级基础数据
        StatisticsCache.get_rating_basis_list(100)
        
        # 预加载最近企业
        StatisticsCache.get_recent_companies(10)
        
        return {
            'status': 'success',
            'message': '缓存预热成功'
        }
    except Exception as e:
        return {
            'status': 'error',
            'message': f'缓存预热失败: {str(e)}'
        }
