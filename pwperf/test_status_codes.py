"""测试状态码显示"""
import time
import queue
from pwperf.tui.models import RequestResult
from pwperf.tui.aggregator import TUIAggregator

# 创建聚合器
aggregator = TUIAggregator()

# 添加一些测试数据
now_ms = int(time.time() * 1000)

for i in range(10):
    result = RequestResult(
        timestamp=now_ms + i * 100,
        worker_id=0,
        success=True,
        status_code=200,
        response_time=100.0,
        fcp=200.0,
        lcp=300.0,
        tti=400.0,
        dom_content_loaded=150.0,
        load=250.0,
        data_bytes=10000
    )
    aggregator.add_result(result)

# 添加一些 304 状态码
for i in range(3):
    result = RequestResult(
        timestamp=now_ms + (10 + i) * 100,
        worker_id=0,
        success=True,
        status_code=304,
        response_time=50.0,
        fcp=100.0,
        lcp=150.0,
        tti=200.0,
        dom_content_loaded=75.0,
        load=125.0,
        data_bytes=5000
    )
    aggregator.add_result(result)

# 获取状态码分布
status_dist = aggregator.get_status_distribution()
print(f"状态码分布: {status_dist}")
print(f"总结果数: {len(aggregator.all_results)}")

