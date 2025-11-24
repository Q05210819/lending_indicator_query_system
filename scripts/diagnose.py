#!/usr/bin/env python
"""
系统诊断脚本
快速检查系统状态和常见问题
"""
import os
import sys
import django

# 设置 Django 环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Lending_indicator_query_system.settings')
django.setup()

def check_redis():
    """检查 Redis 连接"""
    print("\n[1/5] 检查 Redis 连接...")
    try:
        from django.core.cache import cache
        cache.set('test_key', 'test_value', 10)
        value = cache.get('test_key')
        if value == 'test_value':
            print("✓ Redis 连接正常")
            return True
        else:
            print("✗ Redis 读写异常")
            return False
    except Exception as e:
        print(f"✗ Redis 连接失败: {e}")
        return False


def check_database():
    """检查数据库连接"""
    print("\n[2/5] 检查数据库连接...")
    try:
        from apps.companies.models import CompanyRatingBasis
        count = CompanyRatingBasis.objects.count()
        print(f"✓ 数据库连接正常，共有 {count} 条企业评级数据")
        return True
    except Exception as e:
        print(f"✗ 数据库连接失败: {e}")
        return False


def check_cache_data():
    """检查缓存数据"""
    print("\n[3/5] 检查缓存数据...")
    try:
        from apps.companies.cache_service import StatisticsCache
        
        # 检查统计数据缓存
        data = StatisticsCache.get_statistics()
        print(f"✓ 统计数据缓存正常")
        print(f"  - 企业总数: {data['total_companies']}")
        print(f"  - 授信企业: {data['credit_companies']}")
        print(f"  - 实施企业: {data['execution_companies']}")
        
        return True
    except Exception as e:
        print(f"✗ 缓存数据异常: {e}")
        return False


def check_api_endpoints():
    """检查 API 端点"""
    print("\n[4/5] 检查 API 端点...")
    try:
        from django.test import Client
        from django.test.utils import override_settings
        
        client = Client()
        
        # 测试统计 API（现在允许未认证访问）
        response = client.get('/api/companies/statistics/')
        if response.status_code == 200:
            data = response.json()
            print("✓ 统计 API 正常")
            print(f"  - 返回数据: 企业总数 {data.get('total_companies', 0)}")
        else:
            print(f"✗ 统计 API 异常: {response.status_code}")
            if response.status_code == 401:
                print("  提示: API 需要认证，已添加 AllowAny 权限")
            return False
        
        # 测试评级基础数据 API
        response = client.get('/api/companies/rating_basis/')
        if response.status_code == 200:
            data = response.json()
            print("✓ 评级基础数据 API 正常")
            print(f"  - 返回数据条数: {len(data)}")
        else:
            print(f"✗ 评级基础数据 API 异常: {response.status_code}")
            return False
        
        return True
    except Exception as e:
        print(f"✗ API 端点检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_celery():
    """检查 Celery 状态"""
    print("\n[5/5] 检查 Celery 状态...")
    try:
        from celery import current_app
        
        # 检查 Celery 配置
        print(f"✓ Celery 配置正常")
        print(f"  - Broker: {current_app.conf.broker_url}")
        print(f"  - Backend: {current_app.conf.result_backend}")
        
        # 注意：这里不检查 Worker 是否运行，因为需要单独启动
        print("  ⚠ 请确保 Celery Worker 和 Beat 已启动")
        
        return True
    except Exception as e:
        print(f"✗ Celery 配置异常: {e}")
        return False


def main():
    print("=" * 60)
    print("系统诊断工具")
    print("=" * 60)
    
    results = []
    
    # 执行所有检查
    results.append(("Redis 连接", check_redis()))
    results.append(("数据库连接", check_database()))
    results.append(("缓存数据", check_cache_data()))
    results.append(("API 端点", check_api_endpoints()))
    results.append(("Celery 配置", check_celery()))
    
    # 总结
    print("\n" + "=" * 60)
    print("诊断结果总结")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    print(f"\n总计: {passed}/{total} 项检查通过")
    
    if passed == total:
        print("\n✓ 系统状态正常！")
    else:
        print("\n✗ 系统存在问题，请检查失败项")
        print("\n常见问题解决方案:")
        print("1. Redis 连接失败 → 运行 redis-server")
        print("2. 数据库连接失败 → 检查 .env 配置和数据库服务")
        print("3. 缓存数据异常 → 运行 python scripts/setup_cache.py")
        print("4. API 端点异常 → 检查 Django 服务是否启动")
        print("5. Celery 配置异常 → 检查 Redis 和 Celery 配置")
    
    print("\n" + "=" * 60)


if __name__ == '__main__':
    main()
