"""
Celery 配置文件
"""
import os
from celery import Celery
from celery.schedules import crontab

# 设置 Django 设置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Lending_indicator_query_system.settings')

app = Celery('Lending_indicator_query_system')

# 从 Django 设置中加载配置
app.config_from_object('django.conf:settings', namespace='CELERY')

# 自动发现任务
app.autodiscover_tasks()

# 配置定时任务
app.conf.beat_schedule = {
    # 每15分钟刷新一次统计缓存
    'refresh-statistics-cache-every-15-minutes': {
        'task': 'apps.companies.tasks.refresh_statistics_cache',
        'schedule': crontab(minute='*/15'),  # 每15分钟执行
    },
    # 每天凌晨2点预热缓存
    'warm-up-cache-daily': {
        'task': 'apps.companies.tasks.warm_up_cache',
        'schedule': crontab(hour=2, minute=0),  # 每天凌晨2点
    },
}

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
