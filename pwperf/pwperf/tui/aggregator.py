"""TUI 数据聚合器"""
import time
import statistics
from collections import Counter, deque
from typing import List, Dict, Tuple, Union, Optional
from enum import Enum

from .models import RequestResult, ErrorResult, WindowStats, TotalStats, ErrorType


class TimeScale(Enum):
    """时间尺度枚举"""
    MS_1 = ("1ms", 0.001)
    MS_10 = ("10ms", 0.01)
    MS_100 = ("100ms", 0.1)
    S_1 = ("1s", 1.0)
    S_5 = ("5s", 5.0)
    S_10 = ("10s", 10.0)
    
    def __init__(self, label: str, seconds: float):
        self.label = label
        self.seconds = seconds


class TUIAggregator:
    """TUI 数据聚合器"""
    
    # 时间尺度列表（从小到大）
    TIMESCALES = [
        TimeScale.MS_1,
        TimeScale.MS_10,
        TimeScale.MS_100,
        TimeScale.S_1,
        TimeScale.S_5,
        TimeScale.S_10,
    ]
    
    def __init__(self, timescale: TimeScale = TimeScale.S_10, auto_timescale: bool = True):
        """初始化聚合器

        Args:
            timescale: 初始时间尺度（默认 10 秒）
            auto_timescale: 是否自动调整时间尺度
        """
        self.timescale = timescale
        self.auto_timescale = auto_timescale
        
        # 存储所有结果（限制大小避免内存泄漏）
        self.all_results: deque = deque(maxlen=100000)
        
        # 状态码分布（全局累计）
        self.status_codes: Counter = Counter()
        
        # 错误分布（全局累计）
        self.errors: Counter = Counter()
        
        # 时间序列数据（60 个桶，每秒 1 个，Last 60s）
        self.timeseries_buckets: List[int] = [0] * 60

        # 响应时间直方图桶（8 个桶，动态计算）
        self.histogram_buckets: List[int] = [0] * 8
        
        # 测试开始时间
        self.start_time = time.time()
    
    def add_result(self, result: Union[RequestResult, ErrorResult]) -> None:
        """添加一个结果

        Args:
            result: 请求结果或错误结果
        """
        self.all_results.append(result)

        if isinstance(result, RequestResult):
            # 更新状态码分布
            if result.status_code:
                self.status_codes[result.status_code] += 1

            # 更新时间序列
            self._update_timeseries(result)

            # 更新直方图
            if result.success:
                self._update_histogram(result)

        elif isinstance(result, ErrorResult):
            # 更新错误分布
            self.errors[result.error_type.value] += 1

    def _calculate_percentiles(self, values: List[float]) -> Dict[str, float]:
        """计算百分位数统计

        Args:
            values: 数值列表

        Returns:
            包含 p50, p90, p95, mean, min, max 的字典
        """
        if not values:
            return {
                'p50': 0.0,
                'p90': 0.0,
                'p95': 0.0,
                'mean': 0.0,
                'min': 0.0,
                'max': 0.0
            }

        sorted_values = sorted(values)
        n = len(sorted_values)

        return {
            'p50': sorted_values[int(n * 0.5)] if n > 1 else sorted_values[0],
            'p90': sorted_values[int(n * 0.9)] if n > 1 else sorted_values[0],
            'p95': sorted_values[int(n * 0.95)] if n > 1 else sorted_values[0],
            'mean': statistics.mean(values),
            'min': min(values),
            'max': max(values)
        }
    
    def get_window_stats(self) -> WindowStats:
        """获取时间窗口统计

        Returns:
            时间窗口统计数据
        """
        # 使用最新结果的时间戳作为 "now"，而不是 Python 的当前时间
        # 这样可以避免 JavaScript 和 Python 时钟不同步的问题
        if self.all_results:
            # 找到最新的时间戳（毫秒）
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000  # 转换为秒
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        # 过滤时间窗口内的结果
        window_results = [
            r for r in self.all_results
            if isinstance(r, RequestResult)
            and r.timestamp / 1000 >= window_start
        ]
        
        if not window_results:
            return WindowStats(
                requests=0, success_count=0, error_count=0, success_rate=0.0,
                fastest=0.0, slowest=0.0, average=0.0, median=0.0,
                p90=0.0, p95=0.0, p99=0.0,
                total_bytes=0, rps=0.0
            )
        
        # 统计成功和失败
        success_results = [r for r in window_results if r.success]
        error_results = [r for r in window_results if not r.success]
        
        total_count = len(window_results)
        success_count = len(success_results)
        error_count = len(error_results)
        success_rate = success_count / total_count if total_count > 0 else 0.0
        
        # 响应时间统计（转换为秒）
        if success_results:
            response_times = [r.response_time / 1000 for r in success_results]
            fastest = min(response_times)
            slowest = max(response_times)
            average = statistics.mean(response_times)
            median = statistics.median(response_times)
            
            # 计算百分位数
            sorted_times = sorted(response_times)
            p90 = sorted_times[int(len(sorted_times) * 0.9)] if len(sorted_times) > 1 else sorted_times[0]
            p95 = sorted_times[int(len(sorted_times) * 0.95)] if len(sorted_times) > 1 else sorted_times[0]
            p99 = sorted_times[int(len(sorted_times) * 0.99)] if len(sorted_times) > 1 else sorted_times[0]
        else:
            fastest = slowest = average = median = p90 = p95 = p99 = 0.0
        
        # 数据量统计
        total_bytes = sum(r.data_bytes for r in window_results)
        
        # RPS 计算
        window_duration = self.timescale.seconds
        rps = total_count / window_duration if window_duration > 0 else 0.0

        # TTFB 统计（转换为秒）
        ttfb_values = [r.server_response_time / 1000 for r in success_results if r.server_response_time and r.server_response_time > 0]
        ttfb_stats = self._calculate_percentiles(ttfb_values)

        # FCP 统计（转换为秒）
        fcp_values = [r.fcp / 1000 for r in success_results if r.fcp and r.fcp > 0]
        fcp_stats = self._calculate_percentiles(fcp_values)

        # LCP 统计（转换为秒）
        lcp_values = [r.lcp / 1000 for r in success_results if r.lcp and r.lcp > 0]
        lcp_stats = self._calculate_percentiles(lcp_values)

        # TTI 统计（转换为秒）
        tti_values = [r.tti / 1000 for r in success_results if r.tti and r.tti > 0]
        tti_stats = self._calculate_percentiles(tti_values)

        return WindowStats(
            requests=total_count,
            success_count=success_count,
            error_count=error_count,
            success_rate=success_rate,
            fastest=fastest,
            slowest=slowest,
            average=average,
            median=median,
            p90=p90,
            p95=p95,
            p99=p99,
            total_bytes=total_bytes,
            rps=rps,
            # TTFB 统计
            ttfb_p50=ttfb_stats['p50'],
            ttfb_p90=ttfb_stats['p90'],
            ttfb_p95=ttfb_stats['p95'],
            ttfb_mean=ttfb_stats['mean'],
            ttfb_min=ttfb_stats['min'],
            ttfb_max=ttfb_stats['max'],
            # FCP 统计
            fcp_p50=fcp_stats['p50'],
            fcp_p90=fcp_stats['p90'],
            fcp_p95=fcp_stats['p95'],
            fcp_mean=fcp_stats['mean'],
            fcp_min=fcp_stats['min'],
            fcp_max=fcp_stats['max'],
            # LCP 统计
            lcp_p50=lcp_stats['p50'],
            lcp_p90=lcp_stats['p90'],
            lcp_p95=lcp_stats['p95'],
            lcp_mean=lcp_stats['mean'],
            lcp_min=lcp_stats['min'],
            lcp_max=lcp_stats['max'],
            # TTI 统计
            tti_p50=tti_stats['p50'],
            tti_p90=tti_stats['p90'],
            tti_p95=tti_stats['p95'],
            tti_mean=tti_stats['mean'],
            tti_min=tti_stats['min'],
            tti_max=tti_stats['max'],
            # 保留旧字段以兼容
            fcp_avg=fcp_stats['mean'],
            lcp_avg=lcp_stats['mean'],
            tti_avg=tti_stats['mean']
        )
    
    def get_status_distribution(self) -> List[Tuple[int, int, float]]:
        """获取状态码分布（降序）- 基于时间窗口

        Returns:
            [(状态码, 数量, 百分比), ...]
        """
        # 使用最新结果的时间戳作为 "now"
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        # 过滤时间窗口内的结果
        window_results = [
            r for r in self.all_results
            if isinstance(r, RequestResult)
            and r.timestamp / 1000 >= window_start
            and r.status_code is not None  # 修复：允许 status_code=0
        ]

        if not window_results:
            return []

        # 统计状态码
        status_counter = Counter(r.status_code for r in window_results)
        total = sum(status_counter.values())

        result = [
            (code, count, count / total)
            for code, count in status_counter.most_common()
        ]
        return result
    
    def get_error_distribution(self) -> List[Tuple[str, int, float]]:
        """获取错误分布（降序）- 基于时间窗口

        Returns:
            [(错误类型, 数量, 百分比), ...]
        """
        # 使用最新结果的时间戳作为 "now"
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        # 过滤时间窗口内的错误结果
        window_errors = [
            r for r in self.all_results
            if isinstance(r, ErrorResult)
            and r.timestamp / 1000 >= window_start
        ]

        if not window_errors:
            return []

        # 统计错误类型
        error_counter = Counter(r.error_type.value for r in window_errors)
        total = sum(error_counter.values())

        result = [
            (error_type, count, count / total)
            for error_type, count in error_counter.most_common()
        ]
        return result
    
    def get_timeseries_data(self) -> List[int]:
        """获取时间序列数据（60 个桶，每秒 1 个，Last 60s）

        Returns:
            60 个桶的请求数列表（req/s）
        """
        # 重新计算 Last 60s 的数据
        now = time.time()
        buckets = [0] * 60

        # 遍历所有结果，统计每秒的请求数
        for result in self.all_results:
            if isinstance(result, RequestResult):
                timestamp = result.timestamp / 1000  # 转换为秒
                elapsed = now - timestamp

                # 只统计 Last 60s 的数据
                if 0 <= elapsed < 60:
                    bucket_index = int(elapsed)
                    buckets[59 - bucket_index] += 1  # 反转顺序，最新的在右边

        return buckets
    
    def get_histogram_data(self) -> List[Tuple[str, int]]:
        """获取响应时间直方图数据（动态 8 个桶，参考 pwperf-js）

        Returns:
            [(时间范围, 数量), ...]
        """
        # 获取时间窗口内的成功请求
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        window_results = [
            r for r in self.all_results
            if isinstance(r, RequestResult)
            and r.success
            and r.timestamp / 1000 >= window_start
        ]

        if not window_results:
            return [("No data", 0)] * 8

        # 获取响应时间（毫秒）
        response_times = [r.response_time for r in window_results]
        min_time = min(response_times)
        max_time = max(response_times)
        range_time = max_time - min_time

        # 创建 8 个桶
        bucket_count = 8
        bucket_size = range_time / bucket_count if range_time > 0 else 1
        buckets: List[int] = [0] * bucket_count
        labels: List[str] = []

        # 创建标签
        for i in range(bucket_count):
            start = min_time + i * bucket_size
            end = min_time + (i + 1) * bucket_size
            labels.append(f"{start:.0f}-{end:.0f}ms")

        # 填充桶
        for rt in response_times:
            bucket_index = min(int((rt - min_time) / bucket_size), bucket_count - 1)
            buckets[bucket_index] += 1

        return list(zip(labels, buckets))
    
    def zoom_in(self) -> bool:
        """缩小时间尺度（放大）
        
        Returns:
            是否成功缩放
        """
        current_idx = self.TIMESCALES.index(self.timescale)
        if current_idx > 0:
            self.timescale = self.TIMESCALES[current_idx - 1]
            self.auto_timescale = False  # 手动调整后禁用自动模式
            return True
        return False
    
    def zoom_out(self) -> bool:
        """放大时间尺度（缩小）
        
        Returns:
            是否成功缩放
        """
        current_idx = self.TIMESCALES.index(self.timescale)
        if current_idx < len(self.TIMESCALES) - 1:
            self.timescale = self.TIMESCALES[current_idx + 1]
            self.auto_timescale = False  # 手动调整后禁用自动模式
            return True
        return False
    
    def toggle_auto_timescale(self) -> bool:
        """切换自动/手动时间尺度
        
        Returns:
            切换后的自动模式状态
        """
        self.auto_timescale = not self.auto_timescale
        return self.auto_timescale
    
    def update_auto_timescale(self, total_duration: int) -> None:
        """根据测试总时长自动更新时间尺度

        Args:
            total_duration: 测试总时长（秒）
        """
        if not self.auto_timescale:
            return

        # 调整策略：使用更大的时间窗口以显示更多数据
        # 时间窗口约为总时长的 1/3 到 1/2
        if total_duration <= 15:
            # 短测试：显示最近 5 秒
            self.timescale = TimeScale.S_5
        elif total_duration <= 60:
            # 中等测试：显示最近 10 秒
            self.timescale = TimeScale.S_10
        elif total_duration <= 300:
            # 长测试：显示最近 10 秒
            self.timescale = TimeScale.S_10
        else:
            # 超长测试：显示最近 10 秒
            self.timescale = TimeScale.S_10
    
    def _update_timeseries(self, result: RequestResult) -> None:
        """更新时间序列桶

        Args:
            result: 请求结果
        """
        # 使用最新结果的时间戳作为 "now"，而不是 Python 的当前时间
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds
        result_time = result.timestamp / 1000

        if result_time >= window_start:
            # 计算桶索引
            bucket_duration = self.timescale.seconds / 32
            bucket_idx = int((result_time - window_start) / bucket_duration)
            bucket_idx = min(bucket_idx, 31)  # 确保不超出范围

            # 重新计算所有桶（简化实现）
            self.timeseries_buckets = [0] * 32
            for r in self.all_results:
                if isinstance(r, RequestResult):
                    r_time = r.timestamp / 1000
                    if r_time >= window_start:
                        idx = int((r_time - window_start) / bucket_duration)
                        idx = min(idx, 31)
                        self.timeseries_buckets[idx] += 1
    
    def _update_histogram(self, result: RequestResult) -> None:
        """更新响应时间直方图桶

        Args:
            result: 请求结果
        """
        response_time = result.response_time

        # 确定桶索引
        if response_time < 50:
            bucket_idx = 0
        elif response_time < 100:
            bucket_idx = 1
        elif response_time < 200:
            bucket_idx = 2
        elif response_time < 500:
            bucket_idx = 3
        elif response_time < 1000:
            bucket_idx = 4
        else:
            bucket_idx = 5

        # 重新计算所有桶（简化实现）
        # 使用最新结果的时间戳作为 "now"，而不是 Python 的当前时间
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        self.histogram_buckets = [0] * 6
        for r in self.all_results:
            if isinstance(r, RequestResult) and r.success:
                r_time = r.timestamp / 1000
                if r_time >= window_start:
                    rt = r.response_time
                    if rt < 50:
                        idx = 0
                    elif rt < 100:
                        idx = 1
                    elif rt < 200:
                        idx = 2
                    elif rt < 500:
                        idx = 3
                    elif rt < 1000:
                        idx = 4
                    else:
                        idx = 5
                    self.histogram_buckets[idx] += 1

    def get_total_stats(self) -> TotalStats:
        """获取总体统计（整个测试期间的 Min/Max/Avg）

        Returns:
            TotalStats 对象
        """
        # 过滤成功的请求结果
        success_results = [
            r for r in self.all_results
            if isinstance(r, RequestResult) and r.success
        ]

        if not success_results:
            return TotalStats()

        # Response Time (毫秒 -> 秒)
        response_times = [r.response_time / 1000 for r in success_results]
        response_time_min = min(response_times)
        response_time_max = max(response_times)
        response_time_avg = statistics.mean(response_times)

        # Server Response Time (TTFB)
        server_response_values = [
            r.server_response_time / 1000 for r in success_results
            if r.server_response_time and r.server_response_time > 0
        ]
        if server_response_values:
            server_response_min = min(server_response_values)
            server_response_max = max(server_response_values)
            server_response_avg = statistics.mean(server_response_values)
        else:
            server_response_min = server_response_max = server_response_avg = 0.0

        # DOM Content Loaded
        dom_content_loaded_values = [
            r.dom_content_loaded / 1000 for r in success_results
            if r.dom_content_loaded and r.dom_content_loaded > 0
        ]
        if dom_content_loaded_values:
            dom_content_loaded_min = min(dom_content_loaded_values)
            dom_content_loaded_max = max(dom_content_loaded_values)
            dom_content_loaded_avg = statistics.mean(dom_content_loaded_values)
        else:
            dom_content_loaded_min = dom_content_loaded_max = dom_content_loaded_avg = 0.0

        # Load
        load_values = [
            r.load / 1000 for r in success_results
            if r.load and r.load > 0
        ]
        if load_values:
            load_min = min(load_values)
            load_max = max(load_values)
            load_avg = statistics.mean(load_values)
        else:
            load_min = load_max = load_avg = 0.0

        # FCP
        fcp_values = [
            r.fcp / 1000 for r in success_results
            if r.fcp and r.fcp > 0
        ]
        if fcp_values:
            fcp_min = min(fcp_values)
            fcp_max = max(fcp_values)
            fcp_avg = statistics.mean(fcp_values)
        else:
            fcp_min = fcp_max = fcp_avg = 0.0

        # LCP
        lcp_values = [
            r.lcp / 1000 for r in success_results
            if r.lcp and r.lcp > 0
        ]
        if lcp_values:
            lcp_min = min(lcp_values)
            lcp_max = max(lcp_values)
            lcp_avg = statistics.mean(lcp_values)
        else:
            lcp_min = lcp_max = lcp_avg = 0.0

        # TTI
        tti_values = [
            r.tti / 1000 for r in success_results
            if r.tti and r.tti > 0
        ]
        if tti_values:
            tti_min = min(tti_values)
            tti_max = max(tti_values)
            tti_avg = statistics.mean(tti_values)
        else:
            tti_min = tti_max = tti_avg = 0.0

        return TotalStats(
            response_time_min=response_time_min,
            response_time_max=response_time_max,
            response_time_avg=response_time_avg,
            server_response_min=server_response_min,
            server_response_max=server_response_max,
            server_response_avg=server_response_avg,
            dom_content_loaded_min=dom_content_loaded_min,
            dom_content_loaded_max=dom_content_loaded_max,
            dom_content_loaded_avg=dom_content_loaded_avg,
            load_min=load_min,
            load_max=load_max,
            load_avg=load_avg,
            fcp_min=fcp_min,
            fcp_max=fcp_max,
            fcp_avg=fcp_avg,
            lcp_min=lcp_min,
            lcp_max=lcp_max,
            lcp_avg=lcp_avg,
            tti_min=tti_min,
            tti_max=tti_max,
            tti_avg=tti_avg
        )

