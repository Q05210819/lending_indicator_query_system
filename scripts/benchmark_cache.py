#!/usr/bin/env python
"""
缓存性能基准测试
对比使用缓存前后的性能差异
"""
import os
import sys
import django
import time
from statistics import mean, median

# 设置 Django 环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Lending_indicator_query_system.settings')
django.setup()

from apps.companies.cache_service import StatisticsCache
from apps.companies.models import CompanyRatingBasis
from django.db.models import Sum


def benchmark_without_cache(iterations=10):
    """测试不使用缓存的性能"""
    print(f"\n【测试1】不使用缓存 (执行 {iterations} 次)")
    print("-" * 60)
    
    times = []
    
    for i in range(iterations):
        start = time.time()
        
        # 模拟原始查询
        total_companies = CompanyRatingBasis.objects.count()
        credit_companies = CompanyRatingBasis.objects.filter(li_an_3__gt=0).count()
        execution_companies = CompanyRatingBasis.objects.filter(zhi_3__gt=0).count()
        
        rating_stats = CompanyRatingBasis.objects.aggregate(
            total_judgment_1y=Sum('cai_1'),
            total_case_1y=Sum('s_an_1'),
            total_filing_1y=Sum('li_an_1'),
            total_execution_1y=Sum('zhi_1'),
        )
        
        elapsed = time.time() - start
        times.append(elapsed)
        print(f"  第 {i+1} 次: {elapsed:.4f} 秒")
    
    print(f"\n  平均时间: {mean(times):.4f} 秒")
    print(f"  中位数: {median(times):.4f} 秒")
    print(f"  最快: {min(times):.4f} 秒")
    print(f"  最慢: {max(times):.4f} 秒")
    
    return times


def benchmark_with_cache(iterations=10):
    """测试使用缓存的性能"""
    print(f"\n【测试2】使用缓存 (执行 {iterations} 次)")
    print("-" * 60)
    
    # 先清除缓存
    StatisticsCache.clear_cache()
    
    times = []
    cache_hits = 0
    
    for i in range(iterations):
        start = time.time()
        
        # 使用缓存服务
        data = StatisticsCache.get_statistics()
        
        elapsed = time.time() - start
        times.append(elapsed)
        
        status = "缓存命中" if i > 0 else "缓存未命中"
        if i > 0:
            cache_hits += 1
        
        print(f"  第 {i+1} 次: {elapsed:.4f} 秒 ({status})")
    
    print(f"\n  平均时间: {mean(times):.4f} 秒")
    print(f"  中位数: {median(times):.4f} 秒")
    print(f"  最快: {min(times):.4f} 秒")
    print(f"  最慢: {max(times):.4f} 秒")
    print(f"  缓存命中率: {(cache_hits/iterations)*100:.1f}%")
    
    return times


def benchmark_concurrent(num_requests=50):
    """测试并发性能"""
    print(f"\n【测试3】并发性能测试 ({num_requests} 个并发请求)")
    print("-" * 60)
    
    import concurrent.futures
    
    # 预热缓存
    StatisticsCache.get_statistics()
    
    def make_request():
        start = time.time()
        StatisticsCache.get_statistics()
        return time.time() - start
    
    start_total = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(make_request) for _ in range(num_requests)]
        times = [f.result() for f in concurrent.futures.as_completed(futures)]
    
    total_time = time.time() - start_total
    
    print(f"  总耗时: {total_time:.4f} 秒")
    print(f"  平均响应时间: {mean(times):.4f} 秒")
    print(f"  吞吐量: {num_requests/total_time:.2f} 请求/秒")
    print(f"  最快响应: {min(times):.4f} 秒")
    print(f"  最慢响应: {max(times):.4f} 秒")


def main():
    print("=" * 60)
    print("缓存性能基准测试")
    print("=" * 60)
    
    # 测试1: 不使用缓存
    times_without = benchmark_without_cache(10)
    
    # 测试2: 使用缓存
    times_with = benchmark_with_cache(10)
    
    # 测试3: 并发性能
    benchmark_concurrent(50)
    
    # 性能对比
    print("\n" + "=" * 60)
    print("性能对比总结")
    print("=" * 60)
    
    avg_without = mean(times_without)
    avg_with = mean(times_with)
    improvement = ((avg_without - avg_with) / avg_without) * 100
    speedup = avg_without / avg_with
    
    print(f"\n  不使用缓存平均时间: {avg_without:.4f} 秒")
    print(f"  使用缓存平均时间: {avg_with:.4f} 秒")
    print(f"  性能提升: {improvement:.1f}%")
    print(f"  速度提升: {speedup:.1f}x")
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
