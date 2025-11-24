#!/usr/bin/env python
"""
缓存监控脚本
实时监控缓存状态和性能
"""
import os
import sys
import django
import time
from datetime import datetime

# 设置 Django 环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Lending_indicator_query_system.settings')
django.setup()

from django.core.cache import cache
from django_redis import get_redis_connection


def format_bytes(bytes_value):
    """格式化字节数"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f} TB"


def monitor_cache():
    """监控缓存状态"""
    try:
        redis_conn = get_redis_connection("default")
        
        # 获取 Redis 信息
        info = redis_conn.info()
        
        print("\n" + "=" * 80)
        print(f"缓存监控 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        
        # Redis 基本信息
        print("\n【Redis 服务器信息】")
        print(f"  版本: {info.get('redis_version', 'N/A')}")
        print(f"  运行时间: {info.get('uptime_in_days', 0)} 天")
        print(f"  连接客户端数: {info.get('connected_clients', 0)}")
        
        # 内存使用
        print("\n【内存使用】")
        print(f"  已使用内存: {format_bytes(info.get('used_memory', 0))}")
        print(f"  内存峰值: {format_bytes(info.get('used_memory_peak', 0))}")
        print(f"  内存碎片率: {info.get('mem_fragmentation_ratio', 0):.2f}")
        
        # 键统计
        print("\n【键统计】")
        total_keys = redis_conn.dbsize()
        print(f"  总键数: {total_keys}")
        
        # 统计相关的键
        stats_keys = redis_conn.keys("statistics:*")
        print(f"  统计缓存键数: {len(stats_keys)}")
        
        if stats_keys:
            print("\n【缓存详情】")
            for key in stats_keys:
                key_str = key.decode() if isinstance(key, bytes) else key
                ttl = redis_conn.ttl(key)
                memory = redis_conn.memory_usage(key)
                
                if ttl > 0:
                    ttl_str = f"{ttl // 60}分{ttl % 60}秒"
                elif ttl == -1:
                    ttl_str = "永久"
                else:
                    ttl_str = "已过期"
                
                print(f"  - {key_str}")
                print(f"    TTL: {ttl_str}")
                print(f"    内存: {format_bytes(memory) if memory else 'N/A'}")
        
        # 性能统计
        print("\n【性能统计】")
        print(f"  命令处理总数: {info.get('total_commands_processed', 0):,}")
        print(f"  每秒操作数: {info.get('instantaneous_ops_per_sec', 0)}")
        print(f"  缓存命中率: {calculate_hit_rate(info):.2f}%")
        
        # 持久化
        print("\n【持久化】")
        print(f"  RDB 最后保存时间: {datetime.fromtimestamp(info.get('rdb_last_save_time', 0)).strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  AOF 启用: {'是' if info.get('aof_enabled', 0) else '否'}")
        
        print("\n" + "=" * 80)
        
    except Exception as e:
        print(f"监控失败: {e}")


def calculate_hit_rate(info):
    """计算缓存命中率"""
    hits = info.get('keyspace_hits', 0)
    misses = info.get('keyspace_misses', 0)
    total = hits + misses
    
    if total == 0:
        return 0.0
    
    return (hits / total) * 100


def continuous_monitor(interval=5):
    """持续监控"""
    print("开始持续监控（按 Ctrl+C 停止）...")
    try:
        while True:
            monitor_cache()
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n\n监控已停止")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Redis 缓存监控工具')
    parser.add_argument('-c', '--continuous', action='store_true', help='持续监控模式')
    parser.add_argument('-i', '--interval', type=int, default=5, help='监控间隔（秒）')
    
    args = parser.parse_args()
    
    if args.continuous:
        continuous_monitor(args.interval)
    else:
        monitor_cache()
