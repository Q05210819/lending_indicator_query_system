#!/usr/bin/env python
"""
缓存初始化脚本
用于首次部署或重置缓存时使用
"""
import os
import sys
import django

# 设置 Django 环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Lending_indicator_query_system.settings')
django.setup()

from apps.companies.cache_service import StatisticsCache
from django.core.cache import cache


def main():
    print("=" * 60)
    print("缓存初始化脚本")
    print("=" * 60)
    
    # 1. 清除旧缓存
    print("\n[1/4] 清除旧缓存...")
    try:
        result = StatisticsCache.clear_cache()
        print(f"✓ {result['message']}")
    except Exception as e:
        print(f"✗ 清除缓存失败: {e}")
    
    # 2. 预热统计数据缓存
    print("\n[2/4] 预热统计数据缓存...")
    try:
        data = StatisticsCache.get_statistics()
        print(f"✓ 统计数据缓存成功")
        print(f"  - 企业总数: {data['total_companies']}")
        print(f"  - 授信企业: {data['credit_companies']}")
        print(f"  - 实施企业: {data['execution_companies']}")
    except Exception as e:
        print(f"✗ 统计数据缓存失败: {e}")
    
    # 3. 预热评级基础数据
    print("\n[3/4] 预热评级基础数据...")
    try:
        data = StatisticsCache.get_rating_basis_list(100)
        print(f"✓ 评级基础数据缓存成功 (共 {len(data)} 条)")
    except Exception as e:
        print(f"✗ 评级基础数据缓存失败: {e}")
    
    # 4. 预热最近企业数据
    print("\n[4/4] 预热最近企业数据...")
    try:
        data = StatisticsCache.get_recent_companies(10)
        print(f"✓ 最近企业数据缓存成功 (共 {len(data)} 条)")
    except Exception as e:
        print(f"✗ 最近企业数据缓存失败: {e}")
    
    # 5. 验证缓存
    print("\n[验证] 检查缓存状态...")
    try:
        from django_redis import get_redis_connection
        redis_conn = get_redis_connection("default")
        
        keys = redis_conn.keys("statistics:*")
        print(f"✓ 缓存键数量: {len(keys)}")
        for key in keys:
            ttl = redis_conn.ttl(key)
            print(f"  - {key.decode()}: TTL={ttl}秒")
    except Exception as e:
        print(f"✗ 验证缓存失败: {e}")
    
    print("\n" + "=" * 60)
    print("缓存初始化完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
