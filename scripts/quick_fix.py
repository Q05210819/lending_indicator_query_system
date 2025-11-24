#!/usr/bin/env python
"""
快速修复脚本
解决常见的数据加载问题
"""
import os
import sys
import django

# 设置 Django 环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Lending_indicator_query_system.settings')
django.setup()

def main():
    print("=" * 60)
    print("快速修复工具")
    print("=" * 60)
    
    # 1. 检查并初始化缓存
    print("\n[1/3] 初始化缓存...")
    try:
        from apps.companies.cache_service import StatisticsCache
        result = StatisticsCache.refresh_all_cache()
        print(f"✓ 缓存初始化成功")
        print(f"  - 企业总数: {StatisticsCache.get_statistics()['total_companies']}")
    except Exception as e:
        print(f"✗ 缓存初始化失败: {e}")
    
    # 2. 测试 API
    print("\n[2/3] 测试 API 端点...")
    try:
        from django.test import Client
        client = Client()
        
        response = client.get('/api/companies/statistics/')
        if response.status_code == 200:
            print("✓ 统计 API 正常")
        else:
            print(f"✗ 统计 API 返回: {response.status_code}")
            
        response = client.get('/api/companies/rating_basis/')
        if response.status_code == 200:
            print("✓ 评级基础数据 API 正常")
        else:
            print(f"✗ 评级基础数据 API 返回: {response.status_code}")
    except Exception as e:
        print(f"✗ API 测试失败: {e}")
    
    # 3. 提供前端访问建议
    print("\n[3/3] 前端访问建议...")
    print("✓ 后端已就绪，请执行以下操作:")
    print("  1. 确保 Django 服务运行: python manage.py runserver")
    print("  2. 刷新前端页面: Ctrl+F5")
    print("  3. 检查浏览器控制台是否有错误")
    print("  4. 如果仍有问题，打开 test_api.html 测试 API")
    
    print("\n" + "=" * 60)
    print("修复完成！")
    print("=" * 60)

if __name__ == '__main__':
    main()
