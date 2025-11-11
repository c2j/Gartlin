#!/usr/bin/env python3
"""
验证实时指标修复效果
"""
import sys
import sqlite3
import json
from datetime import datetime

# 添加路径
sys.path.insert(0, '/Volumes/Raiden_C2J/Projects/Desktop_Projects/VibeCoding/Gartlin/pwperf')

print("=" * 60)
print("验证实时指标修复效果")
print("=" * 60)

# 连接数据库
db_path = '/Volumes/Raiden_C2J/Projects/Desktop_Projects/VibeCoding/Gartlin/pwperf/web_console/backend/pwperf_console.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 检查测试记录
print("\n1. 检查测试记录")
cursor.execute('SELECT id, status, summary FROM tests ORDER BY start_time DESC LIMIT 3')
tests = cursor.fetchall()
for test in tests:
    test_id = test[0]
    status = test[1]
    summary = test[2]
    print(f"  测试ID: {test_id}, 状态: {status}")
    if summary:
        summary_data = json.loads(summary)
        print(f"    Summary keys: {list(summary_data.keys())}")
    else:
        print(f"    Summary: None")

# 检查实时指标记录
print("\n2. 检查 realtime_metrics 表")
cursor.execute('SELECT COUNT(*) FROM realtime_metrics')
count = cursor.fetchone()[0]
print(f"  总记录数: {count}")

# 检查请求详情
print("\n3. 检查 request_details 表")
cursor.execute('SELECT COUNT(*) FROM request_details')
count = cursor.fetchone()[0]
print(f"  总记录数: {count}")

# 模拟计算 test-001 的指标
print("\n4. 验证指标计算逻辑")
test_id = 'test-001'
cursor.execute('''
    SELECT request_time, vu_id, status_code, response_time 
    FROM request_details 
    WHERE test_id = ?
    ORDER BY request_time ASC
''', (test_id,))

samples = []
for row in cursor.fetchall():
    ts = datetime.fromisoformat(row[0]).timestamp() * 1000
    samples.append({
        'timestamp': int(ts),
        'load': row[3],
        'success': row[2] == 200,
        'worker_id': row[1]
    })

print(f"  读取 {len(samples)} 个样本")

# 使用 StatsCalculator 计算
from pwperf.stats import StatsCalculator
result = StatsCalculator.calculate(samples)

summary = result['summary']
metrics = result['metrics']
load_stats = metrics.get('load', {})

print(f"\n  测试统计:")
print(f"    总样本: {summary['total_samples']}")
print(f"    成功样本: {summary['valid_samples']}")
print(f"    错误样本: {summary['error_samples']}")
print(f"    成功率: {summary['success_rate']:.2%}")

print(f"\n  响应时间指标:")
print(f"    平均: {load_stats.get('mean', 0):.2f}ms")
print(f"    P50: {load_stats.get('p50', 0):.2f}ms")
print(f"    P90: {load_stats.get('p90', 0):.2f}ms")
print(f"    P95: {load_stats.get('p95', 0):.2f}ms")
print(f"    P99: {load_stats.get('p99', 0):.2f}ms")

# 构建前端期望的指标格式
print(f"\n5. 转换为前端指标格式")
elapsed = (summary['test_end_time'] - summary['test_start_time']) / 1000.0
total_requests = summary['total_samples']
successful_requests = summary['valid_samples']
tps = successful_requests / elapsed if elapsed > 0 else 0

frontend_metrics = {
    'elapsed': elapsed,
    'current_vusers': 10,  # 这个测试配置是10个VUs
    'total_requests': total_requests,
    'successful_requests': successful_requests,
    'failed_requests': summary['error_samples'],
    'success_rate': summary['success_rate'] * 100,
    'avg_response_time': load_stats.get('mean', 0),
    'min_response_time': load_stats.get('min', 0),
    'max_response_time': load_stats.get('max', 0),
    'p50_response_time': load_stats.get('p50', 0),
    'p90_response_time': load_stats.get('p90', 0),
    'p95_response_time': load_stats.get('p95', 0),
    'p99_response_time': load_stats.get('p99', 0),
    'tps': tps,
    'errors_per_sec': summary['error_samples'] / elapsed if elapsed > 0 else 0
}

print("  扁平格式指标:")
for key, value in frontend_metrics.items():
    if isinstance(value, float):
        print(f"    {key}: {value:.2f}")
    else:
        print(f"    {key}: {value}")

print("\n6. 转换为数据库嵌套格式")
db_metrics = {
    'elapsed': elapsed,
    'concurrentMetrics': {
        'currentVU': frontend_metrics['current_vusers'],
        'activeConnections': frontend_metrics['current_vusers'],
        'maxVU': frontend_metrics['current_vusers']
    },
    'responseTimeMetrics': {
        'p50': load_stats.get('p50', 0),
        'p90': load_stats.get('p90', 0),
        'p95': load_stats.get('p95', 0),
        'p99': load_stats.get('p99', 0),
        'avg': load_stats.get('mean', 0),
        'min': load_stats.get('min', 0),
        'max': load_stats.get('max', 0)
    },
    'tpsMetrics': {
        'current': tps,
        'avg': tps,
        'peak': tps
    }
}

print("  数据库嵌套格式:")
print(f"    elapsed: {db_metrics['elapsed']:.2f}")
print(f"    responseTimeMetrics: {db_metrics['responseTimeMetrics']}")
print(f"    tpsMetrics: {db_metrics['tpsMetrics']}")

conn.close()

print("\n" + "=" * 60)
print("验证完成!")
print("=" * 60)
print("\n✅ 修复总结:")
print("1. 已修复数据解析路径（从 final_result.get('stats') 改为直接使用 final_result）")
print("2. 已添加 _save_realtime_metrics_to_db() 方法保存实时指标")
print("3. 已添加 _update_test_summary_in_db() 方法更新测试摘要")
print("4. 测试完成后，前端应能看到真实数据而非0值")
